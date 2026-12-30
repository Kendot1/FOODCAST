"""Pure fictional source-identity regressions; no model/provider/DB imports."""
import ast
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

import numpy as np
import pandas as pd
from data.unit_policy import (
    CANONICAL_UNITS, UNIT_AUDIT_ATTR, UNIT_POLICY_ID, UnitEligibilityHold,
    classify_explicit_unit, normalize_unit_token, require_unit_audit,
    has_current_unit_bundle, require_current_unit_bundle,
)
from data.fingerprint import (
    SOURCE_FINGERPRINT_PREFIX, same_source_fingerprint, source_fingerprint,
)

MODEL_ROOT = Path(__file__).resolve().parents[1]
SERIES_KEY = ["product_category", "product_name", "product_variant", "origin", "unit"]
POLICY = "fixed_stride_plus_partition_terminal_v1"


def _row(day, price, **extra):
    return dict(zip(SERIES_KEY, ("Fictional category", "Fictional product",
        "Fictional standard", "Fictional origin", "kg"))) | {
        "report_date": f"2096-01-{day:02}",
        "price_index": price,
        "source_pdf": f"https://example.test/Fictional-January-{day:02}-2096.pdf",
        **extra,
    }


def _raw(flags=(True, True, True)):
    rows = [_row(day, 100+day) for day in (1, 2, 3)]
    if flags is not None:
        for row, flag in zip(rows, flags):
            row["is_observed"] = flag
    return pd.DataFrame(rows)


def _fingerprint(raw):
    return source_fingerprint(raw, SERIES_KEY, _actual_validator(raw))


def _read_ast(path):
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _exact_class_method(tree, class_name, method_name, namespace):
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name)
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == method_name)
    fn.decorator_list = []
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "<exact-method-source>", "exec"), namespace)
    return namespace[method_name]


def _trainer_tree():
    return _read_ast(MODEL_ROOT / "pipeline" / "trainer.py")


def _actual_preprocessor():
    """Execute exact validator class with fake settings only, no config import."""
    tree = _read_ast(MODEL_ROOT / "data" / "preprocessor.py")
    use = [n for n in tree.body if (
        isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SERIES_KEY" for t in n.targets)
        or isinstance(n, ast.FunctionDef) and n.name in {"normalize_unit", "source_date"}
        or isinstance(n, ast.ClassDef) and n.name == "DataPreprocessor"
    )]
    scope = {"pd":pd, "np":np, "re":re, "datetime":datetime,
             "get_settings": lambda: SimpleNamespace(max_fill_days=7),
             "CANONICAL_UNITS":CANONICAL_UNITS, "UNIT_AUDIT_ATTR":UNIT_AUDIT_ATTR,
             "UNIT_POLICY_ID":UNIT_POLICY_ID, "UnitEligibilityHold":UnitEligibilityHold,
             "classify_explicit_unit":classify_explicit_unit, "normalize_unit_token":normalize_unit_token,
             "require_unit_audit":require_unit_audit}
    exec(compile(ast.Module(body=use, type_ignores=[]), "<exact-validator-source>", "exec"), scope)
    return scope["DataPreprocessor"]


def _actual_validator(raw):
    return _actual_preprocessor()().validate(raw)


class _FixturePreprocessor:
    def validate(self, raw):
        return _actual_validator(raw)


class _FixturePath:
    name = "fictional-active"
    def __init__(self, metadata, leaf=""):
        self.metadata, self.leaf = metadata, leaf

    def __truediv__(self, part):
        if part not in ("metadata.json", "test_forecasts.csv"):
            raise AssertionError("Unexpected synthetic bundle path")
        return _FixturePath(self.metadata, part)

    def read_text(self, **kwargs):
        if self.leaf != "metadata.json":
            raise AssertionError("Unexpected synthetic read")
        return json.dumps(self.metadata)

    def exists(self):
        return False


def _active_comparison(stored_fp, current_fp, *, source_cutoffs=None,
                       split=None, metadata_split=None, stride=30, policy=POLICY):
    split = {"test": {"start": "2096-01-01", "end": "2096-01-03"}} if split is None else split
    metadata_split = split if metadata_split is None else metadata_split
    metadata={"data_fingerprint": stored_fp, "split": metadata_split, "metrics":{
        "source_data":{"origin_calendar_policy":"eligible-prefix-serving-grid-v1","unit_eligibility": _actual_validator(_raw()).attrs[UNIT_AUDIT_ATTR]},
        "evaluation_stride_days": stride, "evaluation_origin_policy": policy,
        "test":{"ensemble":{"within_10_accuracy_pct": 80.0, "n": 3}}}}
    counter = Mock(side_effect=ValueError("Synthetic recomputation boundary; no model loaded"))
    inputs = {"json": json, "_jsonable":lambda x:x, "same_source_fingerprint":same_source_fingerprint,
              "require_current_unit_bundle":require_current_unit_bundle,
              "EVALUATION_ORIGIN_POLICY":POLICY,"FeatureBuilder":counter}
    run = _exact_class_method(_trainer_tree(),"TrainingPipeline","_active_champion_metrics",inputs)
    stub = SimpleNamespace(store=SimpleNamespace(active_path=lambda:_FixturePath(metadata)),
                           cfg=SimpleNamespace(evaluation_stride=30))
    return run,stub,split,counter,source_cutoffs


def _recalibrate_comparable(active, parent):
    cls=next(n for n in _trainer_tree().body if isinstance(n,ast.ClassDef) and n.name=="TrainingPipeline")
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=="recalibrate_candidate")
    [assignment]=[n for n in ast.walk(method) if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name) and t.id=="comparable" for t in n.targets)]
    return eval(compile(ast.Expression(assignment.value),"<exact-comparison-expression>","eval"),
                {"same_source_fingerprint":same_source_fingerprint, "has_current_unit_bundle":has_current_unit_bundle},
                {"active":active,"metadata":parent})


class SourceFingerprintTests(unittest.TestCase):
    def test_actual_trainer_wrapper_is_versioned_source_helper(self):
        method = _exact_class_method(_trainer_tree(),"TrainingPipeline","_fingerprint",
                    {"source_fingerprint":source_fingerprint,"SERIES_KEY":SERIES_KEY,"DataPreprocessor":_FixturePreprocessor})
        raw = _raw()
        self.assertEqual(method(raw),_fingerprint(raw))
        self.assertRegex(method(raw),r"^price-source-v4-explicit-unit-origin-grid:[0-9a-f]{64}$")

    def test_actual_observation_selection_changes_identity(self):
        before,after = _raw(),_raw((True,False,True))
        self.assertNotEqual(_fingerprint(before),_fingerprint(after))
        self.assertEqual(_actual_validator(before).is_observed.tolist(),[True,True,True])
        clean = _actual_validator(after)
        self.assertEqual(clean.is_observed.tolist(),[True,False,True])
        self.assertTrue(pd.isna(clean.observed_price.iloc[1]))
        self.assertEqual(clean.price_index.iloc[1],101)
        self.assertEqual(clean.is_observed.sum(),2)
        # Fingerprint of input remains stable under a separate validation call.
        self.assertEqual(_fingerprint(after),_fingerprint(_raw((True,False,True))))

    def test_present_missing_boolean_flag_distinguished_from_absent_column(self):
        absent = _raw(None)
        provided = _raw((True,True,True))
        explicit_nulls = _raw((None,None,None))
        false_flags = _raw((False,False,False))
        self.assertEqual(_actual_validator(absent).is_observed.tolist(),[True,True,True])
        self.assertEqual(_actual_validator(explicit_nulls).is_observed.tolist(),[False,False,False])
        self.assertEqual(_fingerprint(explicit_nulls),_fingerprint(false_flags))
        self.assertNotEqual(_fingerprint(absent),_fingerprint(provided))
        self.assertNotEqual(_fingerprint(absent),_fingerprint(explicit_nulls))

    def test_flag_semantic_equivalence_preserved_not_input_mutated(self):
        raw = _raw((True,False,True))
        nullable = _raw((True,pd.NA,True))
        nullable["is_observed"] = nullable["is_observed"].astype("boolean")
        snapshot = nullable.copy(deep=True)
        self.assertEqual(_fingerprint(raw),_fingerprint(nullable))
        self.assertEqual(_fingerprint(raw),_fingerprint(_raw((1,0,1))))
        self.assertEqual(_fingerprint(raw),_fingerprint(_raw((1.0,0.0,1.0))))
        pd.testing.assert_frame_equal(nullable,snapshot)
        self.assertEqual(_actual_validator(nullable).is_observed.tolist(),[True,False,True])

    def test_invalid_explicit_flags_rejected_like_actual_validator(self):
        for flag in ("True","false","0","",2,-1,0.5):
            with self.subTest(flag=flag):
                raw = _raw((True,flag,True))
                with self.assertRaisesRegex(ValueError,"is_observed must be boolean"):
                    _fingerprint(raw)
                with self.assertRaisesRegex(ValueError,"is_observed must be boolean"):
                    _actual_validator(raw)

    def test_full_identity_date_price_and_source_are_all_bound(self):
        raw = _raw()
        for col in SERIES_KEY+["report_date","price_index","source_pdf"]:
            with self.subTest(column=col):
                changed=raw.copy()
                changed.loc[1,col]=(
                    900 if col=="price_index" else
                    "2096-01-04" if col=="report_date" else "Fictional changed "+col
                )
                self.assertNotEqual(_fingerprint(raw),_fingerprint(changed))
        self.assertNotEqual(_fingerprint(raw),_fingerprint(raw.drop(columns=["source_pdf"])))

    def test_unrelated_column_and_row_order_do_not_change_identity(self):
        raw = _raw((True,False,True))
        reordered = raw.iloc[[2,0,1]].reset_index(drop=True).copy()
        reordered["unused_id"]=["fictional-x","fictional-y","fictional-z"]
        reordered=reordered[reordered.columns[::-1]]
        self.assertEqual(_fingerprint(raw),_fingerprint(reordered))
        doubled=pd.concat([raw,raw.iloc[[0]]],ignore_index=True)
        self.assertNotEqual(_fingerprint(raw),_fingerprint(doubled))
        self.assertEqual(_fingerprint(doubled),_fingerprint(doubled.iloc[::-1]))

    def test_json_escaping_in_values_cannot_create_column_or_row_delimiter_alias(self):
        raw=_raw()
        a,b=raw.copy(),raw.copy()
        a.loc[0,"product_name"]="Fictional A\nB"
        b.loc[0,"product_name"]="Fictional A\\nB"
        self.assertNotEqual(_fingerprint(a),_fingerprint(b))
        a,b=raw.copy(),raw.copy()
        a.loc[0,["product_name","product_variant"]]=["Fictional A,B","C"]
        b.loc[0,["product_name","product_variant"]]=["Fictional A","B,C"]
        self.assertNotEqual(_fingerprint(a),_fingerprint(b))

    def test_version_scheme_legacy_and_malformed_values_cannot_match(self):
        current=_fingerprint(_raw())
        self.assertTrue(same_source_fingerprint(current,current))
        self.assertFalse(same_source_fingerprint(current,_fingerprint(_raw((True,False,True)))))
        for old in (None,True,123,{},[], "a"*64, current[16:], "price-source-v1:"+"a"*64,
                    "price-source-v2:"+"a"*64, "price-source-v2.1:"+"a"*64,
                    SOURCE_FINGERPRINT_PREFIX+"g"*64, SOURCE_FINGERPRINT_PREFIX+"A"*64,
                    SOURCE_FINGERPRINT_PREFIX+"a"*63, SOURCE_FINGERPRINT_PREFIX+"a"*65, current+"\n"):
            with self.subTest(old=old):
                self.assertFalse(same_source_fingerprint(old,old))
                self.assertFalse(same_source_fingerprint(old,current))

    def test_actual_champion_reuse_branch_only_same_current_identity(self):
        fp=_fingerprint(_raw())
        run,stub,split,blocked,cutoffs=_active_comparison(fp,fp)
        result=run(stub,None,None,fp,split,source_availability_cutoffs=cutoffs)
        self.assertEqual(result["evaluation"],"reused_identical_frozen_test")
        blocked.assert_not_called()

    def test_actual_champion_reuse_legacy_holds_before_models_and_current_mismatch_recomputes(self):
        fp=_fingerprint(_raw())
        alternate=_fingerprint(_raw((True,False,True)))
        for old,new,cutoffs in [("a"*64,"a"*64,None),(fp,alternate,None),
                                ("a"*64,fp,None),(None,None,None),(fp,fp,{"fixture":True}),
                                ("price-source-v2.1:"+"a"*64,fp,None)]:
            with self.subTest(old=old,new=new,cutoffs=cutoffs):
                run,stub,split,blocked,cutoffs=_active_comparison(old,new,source_cutoffs=cutoffs)
                with self.assertRaisesRegex(RuntimeError,"Cannot evaluate the active champion"):
                    run(stub,None,None,new,split,source_availability_cutoffs=cutoffs)
                if isinstance(old,str) and old.startswith(SOURCE_FINGERPRINT_PREFIX):
                    blocked.assert_called_once()
                else:
                    blocked.assert_not_called()

    def test_actual_champion_reuse_still_requires_split_stride_origin_policy(self):
        fp=_fingerprint(_raw())
        for other in ({"metadata_split":{"test":{"start":"2096-01-02"}}},{"stride":15},{"policy":"other"}):
            with self.subTest(other=other):
                run,stub,split,blocked,cutoffs=_active_comparison(fp,fp,**other)
                with self.assertRaisesRegex(RuntimeError,"Cannot evaluate the active champion"):
                    run(stub,None,None,fp,split,source_availability_cutoffs=cutoffs)
                blocked.assert_called_once()

    def test_actual_recalibration_comparison_blocks_equal_legacy_missing_or_mixed_flags(self):
        raw=_raw(); fp=_fingerprint(raw);changed=_fingerprint(_raw((True,False,True)))
        def meta(v):
            return {"data_fingerprint":v,"split":{"test":{"start":"2096-01-01"}},
                    "metrics":{"source_data":{"origin_calendar_policy":"eligible-prefix-serving-grid-v1","unit_eligibility":_actual_validator(raw).attrs[UNIT_AUDIT_ATTR]},
                               "evaluation_stride_days":30,"evaluation_origin_policy":POLICY}}
        self.assertTrue(_recalibrate_comparable(meta(fp),meta(fp)))
        for a,b in [(fp,changed),(fp,"a"*64),("a"*64,"a"*64),(None,None)]:
            self.assertFalse(_recalibrate_comparable(meta(a),meta(b)))
        other=meta(fp);other["split"]={}
        self.assertFalse(_recalibrate_comparable(meta(fp),other))
        other=meta(fp);other["metrics"]["evaluation_stride_days"]=15
        self.assertFalse(_recalibrate_comparable(meta(fp),other))

    def test_exact_digest_recipe_fictional_single_row(self):
        raw=pd.DataFrame([_row(1,101,is_observed=True)])
        clean=pd.DataFrame([{**_row(1,101.0,is_observed=True),"report_date":pd.Timestamp("2096-01-01"),
                             "observed_price":101.0}])
        audit=require_unit_audit(_actual_validator(raw).attrs[UNIT_AUDIT_ATTR])
        clean.attrs[UNIT_AUDIT_ATTR]=audit
        raw_fields=SERIES_KEY+["report_date","price_index","source_pdf","is_observed"]
        clean_fields=SERIES_KEY+["report_date","price_index","observed_price","is_observed"]
        key=[["text",v] for v in ["Fictional category","Fictional product","Fictional standard","Fictional origin","kg"]]
        raw_row=key+[["text","2096-01-01"],["integer","101"],["text","https://example.test/Fictional-January-01-2096.pdf"],["bool",True]]
        clean_row=key+[["timestamp","2096-01-01T00:00:00"],["float",float(101).hex()],["float",float(101).hex()],["bool",True]]
        def line(x):return json.dumps(x,ensure_ascii=False,separators=(",",":")).encode("utf-8")+b"\n"
        material=(SOURCE_FINGERPRINT_PREFIX.encode("ascii")+b"\0"+
            line(["unit_policy",UNIT_POLICY_ID,audit])+
            line(["frame","raw",raw_fields,1])+line(raw_row)+
            line(["frame","validated",clean_fields,1])+line(clean_row))
        self.assertEqual(source_fingerprint(raw,SERIES_KEY,clean),SOURCE_FINGERPRINT_PREFIX+hashlib.sha256(material).hexdigest())

    def test_same_raw_with_different_effective_validated_panel_changes_fingerprint(self):
        raw=_raw();clean=_actual_validator(raw);changed=clean.copy()
        changed.loc[1,"observed_price"]=777
        self.assertNotEqual(source_fingerprint(raw,SERIES_KEY,clean),source_fingerprint(raw,SERIES_KEY,changed))
        changed=clean.copy();changed.loc[1,"unit"]="piece"
        self.assertNotEqual(source_fingerprint(raw,SERIES_KEY,clean),source_fingerprint(raw,SERIES_KEY,changed))
        changed=clean.copy();changed.loc[1,"price_index"]=777
        self.assertNotEqual(source_fingerprint(raw,SERIES_KEY,clean),source_fingerprint(raw,SERIES_KEY,changed))

    def test_actual_trainer_wrapper_uses_exact_supplied_panel_without_second_validation(self):
        raw=_raw();clean=_actual_validator(raw);blocked=Mock(side_effect=AssertionError("unexpected validation"))
        method=_exact_class_method(_trainer_tree(),"TrainingPipeline","_fingerprint",
                      {"source_fingerprint":source_fingerprint,"SERIES_KEY":SERIES_KEY,"DataPreprocessor":blocked})
        self.assertEqual(method(raw,clean),source_fingerprint(raw,SERIES_KEY,clean))
        blocked.assert_not_called()
        cls=next(n for n in _trainer_tree().body if isinstance(n,ast.ClassDef) and n.name=="TrainingPipeline")
        for name in ("_train","resume_candidate"):
            fn=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==name)
            calls=[c for c in ast.walk(fn) if isinstance(c,ast.Call)]
            [validate]=[c for c in calls if ast.unparse(c.func)=="self.preprocessor.validate"]
            [fp]=[c for c in calls if ast.unparse(c.func)=="self._fingerprint"]
            [fit]=[c for c in calls if ast.unparse(c.func)==("self.store.begin_run" if name=="_train" else "FeatureBuilder")]
            [finish]=[c for c in calls if ast.unparse(c.func)=="self._finish_candidate"]
            self.assertLess(validate.lineno,fp.lineno)
            self.assertLess(fp.lineno,fit.lineno)
            self.assertEqual([ast.unparse(arg) for arg in fp.args],["raw","clean"])
            [passed]=[kw.value for kw in finish.keywords if kw.arg=="data_fingerprint"]
            self.assertEqual(ast.unparse(passed),"fingerprint")
        finish=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=="_finish_candidate")
        self.assertFalse(any(isinstance(c,ast.Call) and ast.unparse(c.func)=="self._fingerprint" for c in ast.walk(finish)))

    def test_compare_consumer_validates_once_and_binds_the_same_panel_used_for_comparison(self):
        tree=_read_ast(MODEL_ROOT/"evaluation"/"compare_published_paths.py")
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="compare")
        calls=[n for n in ast.walk(fn) if isinstance(n,ast.Call)]
        [validate]=[c for c in calls if ast.unparse(c.func)=="pipeline.preprocessor.validate"]
        [fingerprint]=[c for c in calls if ast.unparse(c.func)=="pipeline._fingerprint"]
        [partitions]=[c for c in calls if ast.unparse(c.func)=="_partitions_from_metadata"]
        self.assertLess(validate.lineno,fingerprint.lineno)
        self.assertEqual([ast.unparse(arg) for arg in fingerprint.args],["raw","clean"])
        self.assertEqual(ast.unparse(partitions.args[0]),"clean")


# Exact independent witness fixtures, corrected equality/reuse expectations only.
class IndependentIdentityRegressions(unittest.TestCase):
    def test_reviewer_positive_valid_canonical_date_rows_and_unicode_are_order_stable(self):
        r=_raw((True,False,True))
        r.loc[0,'product_variant']='Fictional Δ | " 😀'
        r.loc[0,'source_pdf']='https://example.test/Fictional-January-01-2096.pdf?note=a%2Cb'
        s=r.iloc[::-1].copy()
        self.assertEqual(_fingerprint(r),_fingerprint(s))
        pd.testing.assert_frame_equal(_actual_validator(r),_actual_validator(s))
        self.assertTrue(same_source_fingerprint(_fingerprint(r),_fingerprint(s)))
        changed=r.copy();changed.loc[0,'product_variant']='Fictional Δ | " different'
        self.assertFalse(same_source_fingerprint(_fingerprint(r),_fingerprint(changed)))

    def test_corrected_missing_identity_vs_literal_none_same_v2_and_stale_metric_reuse(self):
        # SQL JSON null and a literal string are possible inputs to the current projection;
        # explicit raw_df is also part of the public training method.
        for flags in (None, (True,True,True)):
            base=_raw(flags)
            additional=_row(2,150,product_name=None)
            if flags is not None:additional['is_observed']=True
            missing=pd.concat([base,pd.DataFrame([additional])],ignore_index=True)
            literal=missing.copy();literal.loc[3,'product_name']='None'
            clean_a,clean_b=_actual_validator(missing),_actual_validator(literal)
            self.assertEqual(int(clean_a.is_observed.sum()),3)
            self.assertEqual(int(clean_b.is_observed.sum()),4)
            self.assertEqual(sorted(clean_a.report_date.unique()),sorted(clean_b.report_date.unique()))
            self.assertNotEqual(_fingerprint(missing),_fingerprint(literal))
            self.assertFalse(same_source_fingerprint(_fingerprint(missing),_fingerprint(literal)))
            run,stub,split,blocked,cutoffs=_active_comparison(_fingerprint(missing),_fingerprint(literal))
            with self.assertRaisesRegex(RuntimeError,"Cannot evaluate the active champion"):
                run(stub,None,None,_fingerprint(literal),split,source_availability_cutoffs=cutoffs)
            blocked.assert_called_once()

    def test_corrected_numeric_date_vs_text_same_v2_but_different_validated_calendar_day(self):
        n=pd.DataFrame([_row(1,101,report_date=20960101,is_observed=True)])
        t=pd.DataFrame([_row(1,101,report_date='20960101',is_observed=True)])
        self.assertNotEqual(_fingerprint(n),_fingerprint(t))
        self.assertEqual(str(_actual_validator(n).report_date.iloc[0].date()),'1970-01-01')
        self.assertEqual(str(_actual_validator(t).report_date.iloc[0].date()),'2096-01-01')

    def test_corrected_mixed_date_format_row_order_same_v2_but_changed_observed_population(self):
        iso=[_row(day,100+day,is_observed=True) for day in (1,2,3)]
        slashes=[_row(day,150+day,product_name='Fictional alternate product',report_date=f'01/{day:02}/2096',is_observed=True) for day in (1,2,3)]
        slashes.append(_row(2,160,product_name='Fictional extra series',report_date='01/02/2096',is_observed=True))
        first_iso=pd.DataFrame(iso+slashes)
        first_slash=pd.DataFrame(slashes+iso)
        self.assertNotEqual(_fingerprint(first_iso),_fingerprint(first_slash))
        clean_a,clean_b=_actual_validator(first_iso),_actual_validator(first_slash)
        self.assertEqual(int(clean_a.is_observed.sum()),3)
        self.assertEqual(int(clean_b.is_observed.sum()),4)
        self.assertEqual(sorted(clean_a.report_date.unique()),sorted(clean_b.report_date.unique()))
        run,stub,split,blocked,cutoffs=_active_comparison(_fingerprint(first_iso),_fingerprint(first_slash))
        with self.assertRaisesRegex(RuntimeError,"Cannot evaluate the active champion"):
            run(stub,None,None,_fingerprint(first_slash),split,source_availability_cutoffs=cutoffs)
        blocked.assert_called_once()

    def test_corrected_numeric_conversion_bool_price_and_literal_true_same_v2_but_different_labels(self):
        a=_raw();a['price_index']=a['price_index'].astype(object);a.loc[1,'price_index']=True
        b=a.copy();b.loc[1,'price_index']='True'
        self.assertNotEqual(_fingerprint(a),_fingerprint(b))
        self.assertEqual(int(_actual_validator(a).is_observed.sum()),3)
        self.assertEqual(int(_actual_validator(b).is_observed.sum()),2)

    def test_REVIEW_invalid_flag_in_discarded_raw_row_rejected_by_helper_but_not_validator(self):
        raw=_raw(); extra=pd.DataFrame([_row(2,0,is_observed='not-a-bool')])
        r=pd.concat([raw,extra],ignore_index=True)
        clean=_actual_validator(r);self.assertEqual(int(clean.is_observed.sum()),3)
        with self.assertRaisesRegex(ValueError,'is_observed must be boolean'):_fingerprint(r)

def exact_split(clean):
    split=_exact_class_method(_read_ast(MODEL_ROOT/'data/preprocessor.py'),'DataPreprocessor','split_three',{'np':np})
    bounds=_exact_class_method(_trainer_tree(),'TrainingPipeline','_partition_bounds',{'pd':pd})
    train,val,test=split(clean)
    return {'train':bounds(train),'validation':bounds(val),'test':bounds(test)},test
def exact_reuse(a,b):
    ca,cb=_actual_validator(a),_actual_validator(b)
    sa,ta=exact_split(ca);sb,tb=exact_split(cb)
    assert sa==sb and sa['test']['rows']==3 and sa['test']['observed_rows']==3
    old,new=_fingerprint(a),_fingerprint(b);assert old!=new
    run,stub,_,blocked,cutoffs=_active_comparison(old,new,split=sa,metadata_split=sa)
    try:
        run(stub,cb,tb,new,sb,source_availability_cutoffs=cutoffs)
        raise AssertionError("mismatched effective source reused stale metrics")
    except RuntimeError as error:
        assert "Cannot evaluate the active champion" in str(error)
    blocked.assert_called_once()
    return ta,tb
class CompleteSplitRegressions(unittest.TestCase):
    def test_corrected_swapping_null_literal_across_different_test_prices_survives_exact_complete_partition_gate(self):
        for flags in (False,True):
            def row(day,price,**extra):
                return _row(day,price,**({'is_observed':True} if flags else {}),**extra)
            raw=pd.DataFrame([row(day,100+day) for day in range(1,11)]+[
                row(10,301,product_name=None),row(10,401,product_name='None')])
            swapped=raw.copy()
            swapped.loc[10,'product_name']='None';swapped.loc[11,'product_name']=None
            ta,tb=exact_reuse(raw,swapped)
            self.assertEqual(ta.loc[ta.product_name.eq('None'),'observed_price'].tolist(),[401])
            self.assertEqual(tb.loc[tb.product_name.eq('None'),'observed_price'].tolist(),[301])

    def test_corrected_balanced_mixed_date_row_order_survives_exact_complete_partition_gate(self):
        a=[_row(day,100+day,is_observed=True) for day in range(1,21)]
        b=[_row(day,200+day,product_name='Fictional alternate product',report_date=f'01/{day:02}/2096',is_observed=True) for day in range(1,21)]
        ta,tb=exact_reuse(pd.DataFrame(a+b),pd.DataFrame(b+a))
        self.assertEqual(ta.observed_price.tolist(),[118,119,120])
        self.assertEqual(tb.observed_price.tolist(),[218,219,220])


if __name__ == "__main__":
    unittest.main()
