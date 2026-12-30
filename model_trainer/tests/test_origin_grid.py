"""Fictional source-only prefix chronology/serving grid regressions."""
import ast
import unittest
from types import SimpleNamespace
import numpy as np
import pandas as pd
from test_source_fingerprint import _actual_preprocessor, _actual_validator, SERIES_KEY
from test_unit_policy import row, method
from data.unit_policy import has_current_unit_bundle, UNIT_AUDIT_ATTR
from data.fingerprint import source_fingerprint

class OriginGridTests(unittest.TestCase):
    def setUp(self):
        self.cls = _actual_preprocessor()
        self.rows = [row(1,"kg",100,product_name="A"),
                     row(2,None,999,product_name="A"),
                     row(1,"kg",100,product_name="B"),
                     row(2,"kg",120,product_name="B")]
        self.cutoff = pd.Timestamp("2096-01-02")
    def grid(self, rows, cutoff=None, cap=7):
        return self.cls.origin_calendar_view(_actual_validator(pd.DataFrame(rows)),
                    self.cutoff if cutoff is None else cutoff, cap)
    def returns(self, grid):
        fn=method("features/builder.py","category_return_history","FeatureBuilder")
        fn.decorator_list=[]
        scope={"SERIES_KEY":SERIES_KEY}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),"<exact-category-return>","exec"),scope)
        return scope["category_return_history"](grid)
    def test_original_point_20_to_point_10_witness_and_corrected_invariance(self):
        raw_prefix = _actual_validator(pd.DataFrame(self.rows))
        appended = self.rows+[row(3,"kg",130,product_name="A")]
        raw_full = _actual_validator(pd.DataFrame(appended))
        self.assertAlmostEqual(self.returns(raw_prefix).category_return.iloc[-1],.20)
        self.assertAlmostEqual(self.returns(raw_full.loc[raw_full.report_date<=self.cutoff]).category_return.iloc[-1],.10)
        a,aa=self.grid(self.rows);b,bb=self.grid(appended)
        self.assertAlmostEqual(self.returns(a).category_return.iloc[-1],.10)
        self.assertAlmostEqual(self.returns(b).category_return.iloc[-1],.10)
        pd.testing.assert_frame_equal(a[SERIES_KEY+["report_date","price_index","observed_price","is_observed"]],
                                      b[SERIES_KEY+["report_date","price_index","observed_price","is_observed"]],check_dtype=False)
        self.assertEqual(aa,bb)
        a2=a[(a.product_name=="A") & (a.report_date==self.cutoff)].iloc[0]
        self.assertFalse(a2.is_observed);self.assertTrue(pd.isna(a2.observed_price))
        self.assertEqual(a2.price_index,100)
        self.assertNotIn(999,a.price_index.tolist())
        self.assertNotIn(UNIT_AUDIT_ATTR,a.attrs)
    def test_future_unknown_new_series_and_copied_rows_do_not_extend_prefix_vocabulary(self):
        a,aa=self.grid(self.rows)
        b,bb=self.grid(self.rows+[row(4,"piece",3,product_name="future"),
              row(3,None,555,product_name="A"),
              row(3,"kg",9999,product_name="A",is_observed=False)])
        self.assertEqual(aa,bb)
        self.assertEqual(sorted(b.product_name.unique()),["A","B"])
        pd.testing.assert_frame_equal(a[SERIES_KEY+["report_date","price_index","is_observed"]],
                                      b[SERIES_KEY+["report_date","price_index","is_observed"]],check_dtype=False)
    def test_fill_cap_and_unavailable_series_never_removed_or_new_truth(self):
        grid,audit=self.grid(self.rows,pd.Timestamp("2096-01-09"))
        anchors=grid.loc[grid.report_date==pd.Timestamp("2096-01-09")].set_index("product_name")
        self.assertTrue(pd.isna(anchors.loc["A","price_index"]))
        self.assertEqual(anchors.loc["B","price_index"],120)
        self.assertEqual(audit["origin_available_series"],1)
        self.assertEqual(audit["origin_unavailable_series"],1)
        self.assertEqual(audit["observed_rows"],3)
    def test_empty_prefix_remains_empty_with_zero_coverage(self):
        grid,audit=self.grid(self.rows,pd.Timestamp("2095-12-31"))
        self.assertTrue(grid.empty);self.assertEqual(audit["origin_calendar_series"],0)
    def test_legacy_bundle_does_not_claim_grid_compatibility(self):
        raw=pd.DataFrame(self.rows);panel=_actual_validator(raw)
        fp=source_fingerprint(raw,SERIES_KEY,panel)
        source={"unit_eligibility":panel.attrs[UNIT_AUDIT_ATTR]}
        metadata={"data_fingerprint":fp,"metrics":{"source_data":source}}
        self.assertFalse(has_current_unit_bundle(metadata))
        source["origin_calendar_policy"]="eligible-prefix-serving-grid-v1"
        self.assertTrue(has_current_unit_bundle(metadata))
        metadata["data_fingerprint"]="price-source-v3-explicit-unit:"+fp.split(":")[1]
        self.assertFalse(has_current_unit_bundle(metadata))
    def test_all_historical_and_serving_call_sites_use_shared_kernel(self):
        self.assertIn("DataPreprocessor.origin_calendar_view",ast.unparse(method("pipeline/prediction_writer.py","_extend_inputs_to_origin","PredictionWriter")))
        self.assertIn("DataPreprocessor.origin_calendar_view",ast.unparse(method("evaluation/freeze.py","extend_inputs")))
        self.assertIn("DataPreprocessor.origin_calendar_view",ast.unparse(method("data/preprocessor.py","source_input_view","DataPreprocessor")))
        for m in ("_backtest_as_of_sources","_source_asof_training_features","_train"):
            self.assertIn("origin_calendar_view",ast.unparse(method("pipeline/trainer.py",m,"TrainingPipeline")))
        self.assertIn("_backtest_as_of_sources",ast.unparse(method("pipeline/trainer.py","_backtest","TrainingPipeline")))
        self.assertNotIn("builder.transform(clean)",ast.unparse(method("pipeline/trainer.py","_train","TrainingPipeline")))

    def test_writer_executes_same_grid_as_historical_origin(self):
        fn=method("pipeline/prediction_writer.py","_extend_inputs_to_origin","PredictionWriter")
        fn.decorator_list=[]
        scope={"pd":pd,"DataPreprocessor":self.cls}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),"<exact-writer-grid>","exec"),scope)
        panel=_actual_validator(pd.DataFrame(self.rows))
        writer=scope["_extend_inputs_to_origin"](panel,self.cutoff,7)
        expected,_=self.grid(self.rows)
        pd.testing.assert_frame_equal(writer,expected,check_dtype=False)

    def test_exact_default_backtest_dispatch_and_origin_preparation(self):
        fn=method("pipeline/trainer.py","_backtest_as_of_sources","TrainingPipeline")
        fn.decorator_list=[]
        fn_default=method("pipeline/trainer.py","_backtest","TrainingPipeline")
        fn_default.decorator_list=[]
        category_fn=method("features/builder.py","category_return_history","FeatureBuilder")
        category_fn.decorator_list=[]
        scope={"pd":pd,"np":np,"SERIES_KEY":SERIES_KEY}
        exec(compile(ast.Module(body=[category_fn],type_ignores=[]),"<category>", "exec"),scope)
        scope["FeatureBuilder"]=SimpleNamespace(category_return_history=scope["category_return_history"])
        exec(compile(ast.Module(body=[fn,fn_default],type_ignores=[]),"<exact-backtest>", "exec"),scope)
        # Pure preparation spy. Empty paths force the existing no-label stop;
        # no real or synthetic prediction math, model, or writer is invoked.
        class StopEngine:
            def __init__(self): self.calls=[]
            def _prepare(self, history, featured, market):
                self.calls.append((history.copy(),featured,list(market)))
                return None
            def forecast_many(self,cases,horizon):
                raise ValueError("fixture stops before forecast")
        pipeline=SimpleNamespace(cfg=SimpleNamespace(monthly_horizon=30,evaluation_stride=30,max_fill_days=7),
                                 preprocessor=self.cls(),_evaluation_origins=lambda *a:[self.cutoff])
        pipeline._backtest_as_of_sources=lambda *a,**kw:scope["_backtest_as_of_sources"](pipeline,*a,**kw)
        histories=[]
        for rows in (self.rows,self.rows+[row(3,"kg",130,product_name="A")]):
            clean=_actual_validator(pd.DataFrame(rows));engine=StopEngine()
            with self.assertRaisesRegex(ValueError,"fixture stops before forecast"):
                scope["_backtest"](pipeline,clean,object(),clean,engine)
            self.assertEqual(len(engine.calls),2)
            for history,featured,market in engine.calls:
                self.assertIsNone(featured);self.assertAlmostEqual(market[-1],.10)
                self.assertEqual(history.report_date.iloc[-1],self.cutoff)
            histories.append(engine.calls)
        for a,b in zip(*histories):
            pd.testing.assert_frame_equal(a[0][SERIES_KEY+["report_date","price_index","observed_price","is_observed"]],
                                          b[0][SERIES_KEY+["report_date","price_index","observed_price","is_observed"]],check_dtype=False)

    def test_training_audit_distinguishes_default_grid_strict_and_missing_evidence(self):
        fn=method("pipeline/trainer.py","_training_source_audit","TrainingPipeline")
        fn.decorator_list=[]
        scope={"pd":pd}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),"<training-audit>", "exec"),scope)
        pipeline=SimpleNamespace(preprocessor=SimpleNamespace(
            source_target_availability=lambda *a:(None,{"labels_available_by_fit_cutoff":1})))
        for fixture,expected,filtered in [
            ({"status":"origin_calendar_reconstructed",
              "origin_calendar_policy":"eligible-prefix-serving-grid-v1",
              "origin_calendar_coverage":[{"origin_report_date":"2096-01-02"}]},
             "report_date_only_origin_grid_reconstructed",False),
            ({"status":"report_date_asof_reconstructed"},
             "report_date_as_of_origins",True),
            ({"status":"origin_calendar_reconstructed","origin_calendar_policy":"old"},
             "not_reconstructed",False),
            ({"status":"unknown"},"not_reconstructed",False),
            (None,"not_reconstructed",False),
        ]:
            with self.subTest(expected=expected,fixture=fixture):
                audit=scope["_training_source_audit"](pipeline,pd.DataFrame(),
                    available_through="fictional-cutoff",feature_audit=fixture,
                    label_filtering_applied=filtered)
                self.assertEqual(audit["feature_availability_status"],expected)
                self.assertIs(audit["feature_availability_audit"],fixture)
                self.assertIs(audit["point_in_time_training_verified"],False)
                self.assertIs(audit["training_label_filtering_applied"],filtered)
