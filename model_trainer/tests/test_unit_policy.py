"""Fictional explicit-unit policy tests; no real model/provider or DB."""
import ast
from pathlib import Path
import unittest
from unittest.mock import Mock

import numpy as np
import pandas as pd

from data.fingerprint import source_fingerprint, same_source_fingerprint
from data.unit_policy import (
    UNIT_POLICY_ID, UNIT_AUDIT_ATTR, SOURCE_FINGERPRINT_PREFIX, UnitEligibilityHold,
    classify_explicit_unit, require_unit_audit, require_complete_unit_coverage,
    has_current_unit_bundle, require_current_unit_bundle,
)
from test_source_fingerprint import (
    _actual_validator, _row, _raw, _active_comparison, _fingerprint, SERIES_KEY,
)

ROOT = Path(__file__).resolve().parents[1]


def row(day, unit, price=100, **extra):
    return _row(day, price, unit=unit, is_observed=True) | extra


def prepare(rows):
    return _actual_validator(pd.DataFrame(rows))


def audit(panel):
    return require_unit_audit(panel.attrs[UNIT_AUDIT_ATTR])


def method(path, name, cls=None):
    body = ast.parse((ROOT / path).read_text(encoding="utf-8")).body
    if cls is not None:
        body = next(n for n in body if isinstance(n, ast.ClassDef) and n.name == cls).body
    return next(n for n in body if isinstance(n, ast.FunctionDef) and n.name == name)


def first_call(fn, name):
    calls = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n.func) == name]
    if not calls:
        raise AssertionError("Missing call: " + name)
    return min(calls)


class ExplicitRowUnitTests(unittest.TestCase):
    def test_future_unique_unit_never_relabels_earlier_unknown_rows(self):
        rows = [row(1, None, 100), row(2, "unknown", 120)]
        with self.assertRaises(UnitEligibilityHold) as hold:
            prepare(rows)
        self.assertEqual(hold.exception.unit_audit["unit_held_rows"], 2)
        clean = prepare(rows + [row(3, "kg", 130)])
        self.assertEqual(clean.unit.tolist(), ["kg"])
        self.assertEqual(clean.report_date.tolist(), [pd.Timestamp("2096-01-03")])
        self.assertEqual(audit(clean)["unit_held_rows"], 2)
        self.assertEqual(audit(clean)["eligible_raw_rows"], 1)

    def test_append_second_known_unit_does_not_reclassify_past_pattern(self):
        rows = [row(1, "kg", 100), row(2, "unknown", 120)]
        before = prepare(rows)
        after = prepare(rows + [row(3, "piece", 9)])
        prior = after.loc[after.report_date <= pd.Timestamp("2096-01-02")]
        self.assertEqual(prior[SERIES_KEY + ["report_date", "observed_price"]].to_dict("records"),
                         before[SERIES_KEY + ["report_date", "observed_price"]].to_dict("records"))
        self.assertEqual(before.observed_price.tolist(), [100])
        self.assertEqual(audit(after)["unit_held_rows"], 1)
        self.assertEqual(sorted(after.unit.unique()), ["kg", "piece"])

    def test_exact_category_return_does_not_inherit_unresolved_row_price(self):
        rows=[row(1,"kg",100),row(2,None,120)]
        before=prepare(rows);after=prepare(rows+[row(3,"piece",9)])
        prior=after.loc[after.report_date <= pd.Timestamp("2096-01-02")]
        # Exact category-return implementation, no model or timezone conversion.
        fn=method("features/builder.py","category_return_history","FeatureBuilder")
        fn.decorator_list=[]
        scope={"SERIES_KEY": SERIES_KEY}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),"<exact-category-return>","exec"),scope)
        lhs=scope["category_return_history"](before)
        rhs=scope["category_return_history"](prior)
        pd.testing.assert_frame_equal(lhs,rhs)
        self.assertTrue(lhs.category_return.isna().all())

    def test_future_invalid_or_copied_row_never_supplies_missing_unit(self):
        prior = [row(1, "kg"), row(2, None)]
        for suffix in (row(3, "piece", -1), row(3, "piece", report_date="bad"),
                       row(3, "piece", is_observed=False)):
            with self.subTest(suffix=suffix):
                clean = prepare(prior + [suffix])
                self.assertEqual(audit(clean)["unit_held_rows"], 1)
                self.assertFalse(clean.loc[clean.report_date.eq(pd.Timestamp("2096-01-02")), "is_observed"].any())
                self.assertEqual(clean.loc[clean.is_observed, "unit"].tolist(), ["kg"])

    def test_ambiguous_same_date_observed_siblings_held_invariant_under_future_unit(self):
        rows = [row(1,"kg",100),row(1,None,101),row(2,"kg",102)]
        for suffix in ([], [row(3,"piece",9)]):
            clean=prepare(rows+suffix)
            self.assertEqual(audit(clean)["unit_held_reasons"], {
                "ambiguous_same_day_observed_sibling":1, "missing_unit":1})
            self.assertFalse(clean.report_date.eq(pd.Timestamp("2096-01-01")).any())
        with self.assertRaisesRegex(ValueError,"Conflicting observed prices"):
            prepare([row(1,"kg",100),row(1,"per kg",101)])

    def test_copied_unknown_cannot_quarantine_known_observed_sibling(self):
        clean=prepare([row(1,"kg",100),row(1,None,101,is_observed=False)])
        self.assertEqual(clean.observed_price.tolist(),[100])
        self.assertEqual(audit(clean)["unit_held_nonobserved_rows"],1)
        self.assertEqual(audit(clean)["unit_held_observed_rows"],0)

    def test_no_inference_across_partial_identity_dimensions(self):
        for field,value in [("product_category","Other"),("product_name","Other"),
                            ("product_variant","Other"),("origin","Other")]:
            clean=prepare([row(1,None),row(2,"kg",**{field:value})])
            self.assertEqual(clean.unit.tolist(),["kg"])
            self.assertEqual(audit(clean)["unit_held_rows"],1)

    def test_blank_missing_unsupported_type_and_unit_are_held(self):
        rows=[row(1,"kg")]+[row(d,u) for d,u in enumerate(
              (None,pd.NA,np.nan,"", "   "," UNKNOWN ","null","None","ounce",17,True),2)]
        clean=prepare(rows)
        self.assertEqual(audit(clean)["unit_held_reasons"],{
            "missing_unit":8,"unsupported_unit":1,"invalid_unit_type":2})
        self.assertEqual(audit(clean)["eligible_raw_rows"],1)

    def test_explicit_supported_aliases_and_canonical_vocabulary(self):
        pairs={"kg":"kg"," per kg ":"kg","KILOGRAM":"kg","pc":"piece","per piece":"piece",
               "piece":"piece","l":"liter","1 liter":"liter","1l":"liter","liter":"liter",
               "350 ml":"350ml","350ml":"350ml","milliliter":"ml","ml":"ml",
               "btl":"bottle","bottle":"bottle"}
        for raw,canonical in pairs.items():
            with self.subTest(raw=raw):
                self.assertEqual(classify_explicit_unit(raw,"Fictional","Fictional","A"),(canonical,None))

    def test_explicit_oil_and_egg_units_only_no_product_implied_default(self):
        self.assertEqual(classify_explicit_unit("l","Oils","Fictional","1l"),("liter",None))
        self.assertEqual(classify_explicit_unit("350 ml","Oils","Fictional","350ml"),("350ml",None))
        self.assertEqual(classify_explicit_unit("pc","Eggs","Chicken Egg","Standard"),("piece",None))
        for raw,cat,prod,variant in [
            (None,"Oils","Fictional","1l"),(None,"Eggs","Chicken Egg","Standard"),
            ("kg","Oils","Fictional","1l"),("liter","Oils","Fictional","350ml"),
            ("kg","Eggs","Chicken Egg","Standard"),("piece","Oils","Chicken Egg","1l")]:
            unit,reason=classify_explicit_unit(raw,cat,prod,variant)
            self.assertIsNone(unit);self.assertIsNotNone(reason)

    def test_actual_panel_explicit_oil_egg_and_no_implicit_unit(self):
        clean=prepare([
            row(1,"l",100,product_category="Oils",product_name="Oil",product_variant="1l"),
            row(2,None,101,product_category="Oils",product_name="Oil",product_variant="1l"),
            row(3,"kg",102,product_category="Oils",product_name="Oil",product_variant="1l"),
            row(1,"350 ml",30,product_category="Oils",product_name="Oil",product_variant="350ml"),
            row(1,"pc",10,product_category="Eggs",product_name="Chicken Egg"),
            row(2,None,11,product_category="Eggs",product_name="Chicken Egg"),
            row(3,"kg",12,product_category="Eggs",product_name="Chicken Egg"),
        ])
        self.assertEqual(sorted(clean.unit.tolist()),["350ml","liter","piece"])
        self.assertEqual(audit(clean)["unit_held_reasons"],{
            "explicit_variant_unit_conflict":2,"missing_unit":2})
        self.assertEqual(audit(clean)["canonical_observed_rows"],3)

    def test_audit_counts_raw_valid_held_duplicate_and_panel_without_confusion(self):
        rows=[row(1,"kg",100),row(1,"per kg",100),row(2,None,999),
              row(3,"kg",120),row(4,"kg",120,is_observed=False),row(5,"piece",-1)]
        clean=prepare(rows);a=audit(clean)
        self.assertEqual((a["raw_rows"],a["structurally_invalid_rows"],a["structurally_valid_rows"],
                          a["unit_held_rows"],a["eligible_raw_rows"],a["eligible_observed_raw_rows"],
                          a["canonical_observed_rows"],a["identical_observed_duplicates_collapsed"],
                          a["daily_panel_rows"],a["nonobserved_input_price_rows"]),
                         (6,1,5,1,4,3,2,1,4,2))
        # A synthetic known-series gap may use prior admitted price, never held raw 999 or truth.
        gaps=clean.loc[~clean.is_observed]
        self.assertTrue(gaps.observed_price.isna().all())
        self.assertNotIn(999,clean.price_index.tolist())
        self.assertEqual(gaps.price_index.tolist(),[100,120])
        with self.assertRaisesRegex(ValueError,"Unit-held coverage is not complete"):
            require_complete_unit_coverage(a)
        self.assertEqual(audit(prepare([row(1,"kg")]))["eligible_raw_rows"],1)
        require_complete_unit_coverage(audit(prepare([row(1,"kg")])))

    def test_all_held_receipt_exact_no_panel(self):
        with self.assertRaises(UnitEligibilityHold) as hold:
            prepare([row(1,None),row(2,"unsupported",is_observed=False)])
        self.assertEqual(hold.exception.unit_audit["unit_held_rows"],2)
        self.assertEqual(hold.exception.unit_audit["eligible_raw_rows"],0)
        self.assertEqual(hold.exception.unit_audit["daily_panel_rows"],0)

    def test_unit_policy_fingerprint_binds_held_rows_coverage_and_v2_incompatibility(self):
        frame=pd.DataFrame([row(1,"kg"),row(2,None)])
        clean=_actual_validator(frame);fp=source_fingerprint(frame,SERIES_KEY,clean)
        other=frame.copy();other.loc[1,"unit"]="unsupported"
        self.assertNotEqual(fp,_fingerprint(other))
        self.assertFalse(same_source_fingerprint("price-source-v2.1:"+"a"*64,"price-source-v2.1:"+"a"*64))
        self.assertTrue(fp.startswith(SOURCE_FINGERPRINT_PREFIX))
        tampered=clean.copy();tampered.attrs={}
        with self.assertRaisesRegex(ValueError,"explicit-row unit coverage"):
            source_fingerprint(frame,SERIES_KEY,tampered)
        a=audit(clean);a["unit_held_rows"]=0
        with self.assertRaisesRegex(ValueError,"does not reconcile"):
            require_unit_audit(a)

    def test_bundle_metadata_requires_current_version_and_reconciled_coverage(self):
        raw=_raw(); fp=_fingerprint(raw);a=audit(_actual_validator(raw))
        metadata={"data_fingerprint":fp, "metrics":{"source_data":{"origin_calendar_policy":"eligible-prefix-serving-grid-v1","unit_eligibility":a}}}
        self.assertTrue(has_current_unit_bundle(metadata));require_current_unit_bundle(metadata)
        for other in ({"data_fingerprint":fp},{"data_fingerprint":"price-source-v2.1:"+"a"*64,
                    "metrics":metadata["metrics"]},
                      {"data_fingerprint":fp,"metrics":{"source_data":{"origin_calendar_policy":"eligible-prefix-serving-grid-v1","unit_eligibility":a|{"policy_id":"old"}}}}):
            self.assertFalse(has_current_unit_bundle(other))
            with self.assertRaisesRegex(ValueError,"explicit-row unit policy"):
                require_current_unit_bundle(other)

    def test_legacy_champion_stops_before_any_model_load(self):
        run,stub,split,blocked,cutoffs=_active_comparison("price-source-v2.1:"+"a"*64,_fingerprint(_raw()))
        with self.assertRaisesRegex(RuntimeError,"explicit-row unit policy"):
            run(stub,None,None,_fingerprint(_raw()),split,source_availability_cutoffs=cutoffs)
        blocked.assert_not_called()


class UnitConsumerSourceTests(unittest.TestCase):
    """AST program-order assertions only, never invoke actual writer/registry/model."""
    def test_compatibility_precedes_resume_and_recalibration_model_artifacts(self):
        resume=method("pipeline/trainer.py","resume_candidate","TrainingPipeline")
        self.assertLess(first_call(resume,"require_current_unit_bundle"),first_call(resume,"FeatureBuilder"))
        self.assertLess(first_call(resume,"same_source_fingerprint"),first_call(resume,"FeatureBuilder"))
        recal=method("pipeline/trainer.py","recalibrate_candidate","TrainingPipeline")
        self.assertLess(first_call(recal,"require_current_unit_bundle"),first_call(recal,"self.store.begin_run"))
        registry=method("models/registry.py","load_all","ModelRegistry")
        self.assertLess(first_call(registry,"require_current_unit_bundle"),first_call(registry,"FeatureBuilder"))
        activate=method("models/model_store.py","activate","ModelStore")
        self.assertLess(first_call(activate,"require_current_unit_bundle"),first_call(activate,"verify_promotion_evidence"))

    def test_complete_writer_gate_precedes_product_resolution_and_forecast_paths(self):
        run=method("pipeline/prediction_writer.py","run","PredictionWriter")
        gate=first_call(run,"require_complete_unit_coverage")
        for call in ("self._product_ids","self.check_schema","self._quality_metrics",
                     "self._extend_inputs_to_origin","registry.engine._prepare","self._persistence_fallback","self.db.rpc"):
            self.assertLess(gate,first_call(run,call))
        self.assertLess(first_call(run,"self.preprocessor.validate"),gate)
        freeze=method("evaluation/freeze.py","freeze")
        self.assertLess(first_call(freeze,"require_current_unit_bundle"),first_call(freeze,"DataFetcher"))
        self.assertLess(first_call(freeze,"require_complete_unit_coverage"),first_call(freeze,"output.mkdir"))
        self.assertLess(first_call(freeze,"require_complete_unit_coverage"),first_call(freeze,"registry.engine._prepare"))

    def test_evaluation_replay_compatibility_before_artifact_load(self):
        for path,call in (("evaluation/replay_published_validation.py","FeatureBuilder"),
                          ("evaluation/replay_confidence_validation.py","_load_engine")):
            fn=method(path,"replay")
            self.assertLess(first_call(fn,"require_current_unit_bundle"),first_call(fn,call))
        actuals=method("evaluation/export_actuals.py","canonical_actuals")
        self.assertLess(first_call(actuals,"preprocessor.unit_eligibility"),
                        first_call(actuals,"labels.report_date.dt.strftime"))
        compare=method("evaluation/compare_published_paths.py","compare")
        guards=[n.lineno for n in ast.walk(compare) if isinstance(n,ast.Call)
                and ast.unparse(n.func)=="require_current_unit_bundle"]
        self.assertEqual(len(guards),2)
        self.assertLess(max(guards),first_call(compare,"_load_engine"))


if __name__ == "__main__":
    unittest.main()
