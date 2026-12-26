"""Public synthetic-only readiness examples; no report observations or prospective origins."""
import copy
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

_TOOL = Path(__file__).resolve().parents[1] / "tools" / "dpi_archive_readiness_fixture.py"
_SPEC = importlib.util.spec_from_file_location("foodcast_public_readiness_fixture_exact", _TOOL)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("Exact fixture module unavailable")
m = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(m)
if Path(m.__file__).resolve() != _TOOL.resolve():
    raise RuntimeError("Unexpected fixture module")

START = dt.date(2040, 1, 1)
def D(offset):
    return (START + dt.timedelta(days=offset)).isoformat()

OVERRIDES = {
    "absent": {2,55,111,177,250,333,399,450,600},
    "unlinked_date": {17,415},
    "held_revision": {70,71,100,200,201,280,360,361,480,520},
    "held_suffix": {90,136,240,370,530},
    "held_label_typo_or_range": {145,460},
}
PREOBSERVED = {0,300,550,551,552}
FIXTURE_COLUMNS = [
    "calendar_date","discovery_state","exact_index_section",
    "table_row_position_including_header","literal_date_label",
    "filename_date_hint","advertised_size_label","fixture_href",
    "fixture_capture_status","fixture_discovery_candidate_not_model_ready",
]
FIXTURE_CAPTURE = "2041-10-28T01:23:45.1234567+08:00"
FIXTURE_SHA = "48920ccfd33e7718dd851114ab61da63533f0f829002cd90dc55920b52ff50b6"

def make_index():
    by = {i:state for state, offsets in OVERRIDES.items() for i in offsets}
    if len(by) != sum(map(len,OVERRIDES.values())):
        raise AssertionError("Overlapping fictional states")
    rows = []
    for i in range(666):
        date = START + dt.timedelta(days=i)
        day = date.isoformat()
        state = by.get(i,"plain_link")
        cap = "fixture_preobserved_held" if i in PREOBSERVED else "fixture_not_observed"
        if state == "absent":
            row = [day,state,None,None,None,None,None,None,cap,False]
        else:
            label = day + {"held_revision":" (fictional revision)",
                           "held_suffix":" (fictional suffix)",
                           "held_label_typo_or_range":" (fictional ambiguous label)"}.get(state,"")
            hint = None if state == "unlinked_date" else day
            href = None if state == "unlinked_date" else (
                "https://fixtures.invalid/dpi/"+day+
                {"held_revision":"-revision","held_suffix":"-suffix",
                 "held_label_typo_or_range":"-ambiguous"}.get(state,"")+".pdf")
            row = [day,state,f"{date.year} Synthetic Daily Price Index",i+2,label,hint,
                   "100 KiB (fictional)",href,cap,
                   state=="plain_link" and cap=="fixture_not_observed"]
        rows.append(row)
    return {"schema":"foodcast.dpi.fixture_listing_inventory.v1",
            "columns":FIXTURE_COLUMNS.copy(),"calendar_rows":rows,
            "index_completed_manila":FIXTURE_CAPTURE,
            "index_sha256":hashlib.sha256(b"FOODCAST PUBLIC FICTIONAL INDEX V1").hexdigest(),
            "receipt_sha256":hashlib.sha256(b"FOODCAST PUBLIC FICTIONAL RECEIPT V1").hexdigest(),
            "network_requests":0,"actual_source_admitted":False,
            "model_ready":False,"point_in_time_available":False}

INDEX_BYTES = json.dumps(make_index(),ensure_ascii=False,sort_keys=True,
                         separators=(",",":"),allow_nan=False).encode("utf-8")
if len(INDEX_BYTES)!=125999 or hashlib.sha256(INDEX_BYTES).hexdigest()!=FIXTURE_SHA or m.INDEX_SHA!=FIXTURE_SHA:
    raise AssertionError("Artificial fixture pin mismatch")
INDEX = m.parse_inventory(INDEX_BYTES, FIXTURE_SHA)
UTC = "2041-10-28T12:00:00.7654321+00:00"
MANILA = "2041-10-28T20:00:00.7654321+08:00"
BASE_REASONS = sorted(m.PHYSICAL_NONBLOCKING)

def fake(*parts):
    return hashlib.sha256(("FOODCAST PUBLIC FICTIONAL EVIDENCE V1:" + "|".join(parts)).encode()).hexdigest()

def repin(row, field):
    row[field] = m.keyed_id(row, field)
    return row

def projection():
    return {"schema":"foodcast.dpi.fixture_metadata_projection.v1",
            "mode":"fictional_metadata_fixture",
            "as_of_utc":"2041-11-03T00:00:00.0000000+00:00",
            "as_of_manila":"2041-11-03T08:00:00.0000000+08:00",
            "inventory_sha256":m.INDEX_SHA,"namespace":m.NAMESPACE,
            "series_ids":list(m.SERIES),"receipt_refs":[],"evidence_rows":[],
            "external_admission_refs":[]}

def reference(d, *, schema="foodcast.dpi.fixture_held_review.v1", version="a",
              geometry="a", review="passed", capture="a"):
    result = {"receipt_schema":schema,"report_date":d,"source_url":INDEX[d]["fixture_href"],
              "pdf_sha256":fake("pdf",d,version),"capture_receipt_sha256":fake("capture",d,capture),
              "geometry_receipt_sha256":None if geometry is None else fake("geometry",d,geometry),
              "independent_review_ref_sha256":None if review=="pending" else fake("review",d,geometry or ""),
              "independent_review_state":review,
              "capture_completed_utc":UTC,"capture_completed_manila":MANILA,
              "http_last_modified_as_reported":"2041-10-26T12:34:00+00:00"}
    return repin(result,"ref_id")

def evidence(ref, series, **overrides):
    row={"receipt_ref_id":ref["ref_id"],"report_date":ref["report_date"],"series_id":series,
         "pdf_sha256":ref["pdf_sha256"],"source_url":ref["source_url"],
         "listing_state":INDEX[ref["report_date"]]["discovery_state"],
         "date_status":"exact_calendar_date","geometry_status":"exact_locators",
         "method_status":"arithmetic_mean_printed","scope_status":"ncr_selected_wet_markets",
         "unit_status":"PHP/kg","roster_status":"printed_ordinals","market_roster_count":20,
         "positive_transcription_review_status":"independently_reviewed_held",
         "revision_notice_status":"not_located_bounded","prior_version_delta":"unknown",
         "capture_clock_consistent":True,"feature_ready_at":None,
         "hold_reasons":BASE_REASONS.copy(),"supersedes_diagnostic_ref":None,
         **{f:False for f in m.FALSE_FLAGS}}
    row.update(overrides)
    return repin(row,"row_id")

def add(p, d, *, schema="foodcast.dpi.fixture_held_review.v1",
        version="a", geometry="a", review="passed", capture="a", series=m.SERIES, **changes):
    ref=reference(d,schema=schema,version=version,geometry=geometry,review=review,capture=capture)
    p["receipt_refs"].append(ref)
    rows=[evidence(ref,s,**changes) for s in series]
    p["evidence_rows"].extend(rows)
    return rows

def capture_only(p,d):
    return add(p,d,schema="foodcast.dpi.fixture_capture_metadata.v1",geometry=None,review="pending",
               date_status="unverified",geometry_status="unverified",method_status="unverified",
               scope_status="unverified",unit_status="unverified",roster_status="unknown",
               market_roster_count=None,revision_notice_status="not_checked",
               positive_transcription_review_status="not_checked")

def run(p,split=None, *, raw=None, pin=None):
    raw=m.canonical_bytes(p) if raw is None else raw
    return m.build_readiness(INDEX_BYTES,m.INDEX_SHA,raw,pin or m.digest(raw),split)

def s(r):
    return r["semantic"]

def daily(r,d,i=0):
    return next(x for x in s(r)["ledger"] if x["date"]==d and x["series_id"]==m.SERIES[i])

def win(r,d,i=0):
    return next(x for x in s(r)["windows"] if x["origin"]==d and x["series_id"]==m.SERIES[i])

def baseline():
    p=projection()
    for offset in (0,140,194,300,665):
        changes={"unit_status":"unestablished","positive_transcription_review_status":"no_value"} if offset==300 else {}
        add(p,D(offset),**changes)
    for offset in range(547,551):
        d=D(offset)
        changes={"geometry_status":"unsupported_layout","positive_transcription_review_status":"no_value"} if offset==550 else {}
        rows=add(p,d,schema="foodcast.dpi.fixture_lineage_predecessor.v1",**changes)
        if offset==550:
            ref=reference(d,schema="foodcast.dpi.fixture_lineage_addendum.v1",geometry="addendum")
            p["receipt_refs"].append(ref)
            p["evidence_rows"].extend(evidence(ref,x["series_id"],supersedes_diagnostic_ref=x["row_id"]) for x in rows)
    for offset in (70,71,100,200,201,280):
        changes={"unit_status":"unestablished","positive_transcription_review_status":"no_value",
                 "revision_notice_status":"unknown"}
        if offset==70: changes["scope_status"]="mixed_supermarkets"
        if offset==100: changes["scope_status"]="typo_unresolved"
        if offset==201: changes["date_status"]="printed_date_conflict"
        add(p,D(offset),schema="foodcast.dpi.fixture_revision_held.v1",**changes)
    for offset in range(551,556):
        capture_only(p,D(offset))
    return p

class ReadinessTests(unittest.TestCase):
    def test_01_exact_inventory_denominator(self):
        r=run(projection())
        self.assertEqual(len(s(r)["ledger"]),1998)
        self.assertEqual(len(s(r)["windows"]),1935)
        self.assertEqual([(x["date"],x["series_id"]) for x in s(r)["ledger"]],
                         [(d,v) for d in m.CALENDAR for v in m.SERIES])
        self.assertEqual(s(r)["summary"]["per_series"][m.SERIES[0]]["listing_counts"],m.EXPECTED_STATES)
        self.assertEqual(s(r)["calendar_start"],"2040-01-01"); self.assertEqual(s(r)["calendar_end"],"2041-10-27")
        with self.assertRaisesRegex(m.ReadinessError,"FROZEN_INDEX_REQUIRED"):
            m.parse_inventory(INDEX_BYTES,fake("wrong"))
        for mutate,label in ((lambda v:v["calendar_rows"].pop(),"INDEX_DENOMINATOR"),
                             (lambda v:v["calendar_rows"].__setitem__(1,v["calendar_rows"][0]),"INDEX_CALENDAR"),
                             (lambda v:v["calendar_rows"][0].__setitem__(1,"unknown"),"INDEX_STATE"),
                             (lambda v:v["columns"].reverse(),"INDEX_SCHEMA"),
                             (lambda v:v["calendar_rows"][0].__setitem__(0,"2040-02-30"),"INDEX_CALENDAR"),
                             (lambda v:v.__setitem__("actual_source_admitted",0),"INDEX_AUTHORITY")):
            with self.subTest(label=label):
                v=json.loads(INDEX_BYTES); mutate(v)
                with self.assertRaisesRegex(m.ReadinessError,label): m.validate_inventory(v)

    def test_02_strict_metadata_contract(self):
        p=projection(); add(p,"2041-06-28")
        for field,value,code in (
            ("price","x","EVIDENCE_ROW_SCHEMA"),("actual_price",1,"EVIDENCE_ROW_SCHEMA"),
            ("values",[1,2],"EVIDENCE_ROW_SCHEMA"),("candidate_prevailing_transcription","x","EVIDENCE_ROW_SCHEMA"),
            ("actual_source_admitted",0,"HELD_FLAG_REQUIRED"),("actual_source_admitted","False","HELD_FLAG_REQUIRED"),
            ("model_ready",True,"HELD_FLAG_REQUIRED"),("scope_status","historical_average","EVIDENCE_ENUM"),
            ("unit_status","P/unit","EVIDENCE_ENUM"),("series_id","unknown fictional identity","SERIES_DATE"),
            ("source_url","https://fixtures.invalid/dpi/2041-01-01.pdf","ROW_REF_BINDING"),
            ("pdf_sha256",fake("wrong"),"ROW_REF_BINDING"),("report_date","2041-06-29","ROW_REF_BINDING"),
            ("market_roster_count",True,"ROSTER_COUNT"),("feature_ready_at",UTC,"HELD_CLOCK_OR_FEATURE_FLAG"),
            ("hold_reasons",["UNKNOWN"],"HOLD_REASON_ENUM"),("capture_clock_consistent","False","HELD_CLOCK_OR_FEATURE_FLAG")):
            with self.subTest(field=field,value=value):
                q=copy.deepcopy(p); row=q["evidence_rows"][0]; row[field]=value; repin(row,"row_id")
                with self.assertRaisesRegex(m.ReadinessError,code): run(q)
        for field,value,code in (("mode","actual_metadata_projection","FIXTURE_MODE_REQUIRED"),
                                  ("namespace","da_average","FIXTURE_MODE_REQUIRED"),
                                  ("external_admission_refs",[fake("decision")],"EXTERNAL_ADMISSION_FORBIDDEN"),
                                  ("as_of_manila","2041-11-03T08:00:00.0000001+08:00","STAMP_INSTANT_MISMATCH"),
                                  ("as_of_utc","2041-11-03T00:00:00+08:00","STAMP_OFFSET")):
            with self.subTest(field=field):
                q=copy.deepcopy(p); q[field]=value
                with self.assertRaisesRegex(m.ReadinessError,code): run(q)
        q=copy.deepcopy(p); q["as_of_utc"]="2041-10-27T17:23:45.1234566+00:00"; q["as_of_manila"]="2041-10-28T01:23:45.1234566+08:00"
        with self.assertRaisesRegex(m.ReadinessError,"SNAPSHOT_BEFORE_INDEX"): run(q)
        q=copy.deepcopy(p); q["receipt_refs"][0]["source_url"]="https://example.invalid/dpi/2041-01-01.pdf"; repin(q["receipt_refs"][0],"ref_id")
        with self.assertRaisesRegex(m.ReadinessError,"RECEIPT_LINK_DATE"): run(q)
        q=copy.deepcopy(p); q["receipt_refs"][0]["geometry_receipt_sha256"]="not-hash"; repin(q["receipt_refs"][0],"ref_id")
        with self.assertRaisesRegex(m.ReadinessError,"GEOMETRY_REF"): run(q)
        q=copy.deepcopy(p); q["evidence_rows"][0]["series_id"]="\ud800"
        with self.assertRaisesRegex(m.ReadinessError,"NONCANONICAL_JSON"): run(q)

    def test_03_metadata_aggregation_and_lineage(self):
        p=baseline(); r=run(p)
        self.assertEqual(sum(x["stage"]=="reviewed_held_candidate" for x in s(r)["ledger"]),24)
        self.assertEqual(sum(x["stage"]=="geometry_no_value" for x in s(r)["ledger"]),21)
        self.assertEqual(sum(x["stage"]=="captured_held" for x in s(r)["ledger"]),15)
        self.assertEqual(len(s(r)["superseded_diagnostic_rows"]),3)
        for i in range(3):
            v=daily(r,"2041-07-04",i); self.assertEqual(v["stage"],"reviewed_held_candidate")
            self.assertEqual(len(v["all_diagnostic_row_ids"]),2)
            self.assertEqual(len(v["active_diagnostic_row_ids"]),1)
            self.assertEqual(len(v["version_hashes"]),1); self.assertEqual(len(v["receipt_ref_ids"]),2)
        q=copy.deepcopy(p); new=next(x for x in q["evidence_rows"] if x["supersedes_diagnostic_ref"])
        new["supersedes_diagnostic_ref"]=fake("wrong-prior"); repin(new,"row_id")
        with self.assertRaisesRegex(m.ReadinessError,"SUPERSESSION_CONFLICT"): run(q)
        q=copy.deepcopy(p); new=next(x for x in q["evidence_rows"] if x["supersedes_diagnostic_ref"])
        old=next(x for x in q["evidence_rows"] if x["report_date"]=="2041-07-03")
        new["supersedes_diagnostic_ref"]=old["row_id"]; repin(new,"row_id")
        with self.assertRaisesRegex(m.ReadinessError,"SUPERSESSION_CONFLICT"): run(q)
        q=copy.deepcopy(p); q["receipt_refs"].append(copy.deepcopy(q["receipt_refs"][0])); q["evidence_rows"].append(copy.deepcopy(q["evidence_rows"][0]))
        self.assertEqual(s(run(q)),s(r))
        self.assertNotEqual(run(q)["provenance"]["projection_raw_sha256"],r["provenance"]["projection_raw_sha256"])
        self.assertTrue(all(x["admission_state"]=="unadmitted" and x["actual_source_admitted"] is False for x in s(r)["ledger"]))

    def test_04_versions_scope_unit_and_conflict(self):
        p=projection()
        add(p,"2041-06-28",version="one")
        add(p,"2041-06-28",version="two",geometry="new")
        add(p,"2041-06-29",geometry="first")
        add(p,"2041-06-29",geometry="new",unit_status="unestablished",positive_transcription_review_status="no_value")
        equivalent=add(p,"2041-06-30",geometry="one")
        add(p,"2041-06-30",geometry="two")  # identical diagnostic content, distinct immutable refs
        for d,changes in (("2041-07-01",{"unit_status":"unestablished"}),("2041-07-02",{"scope_status":"mixed_supermarkets"}),
                          ("2041-07-03",{"scope_status":"typo_unresolved"}),("2041-07-04",{"date_status":"printed_date_conflict"}),
                          ("2041-07-05",{"method_status":"incompatible"}),("2041-07-06",{"geometry_status":"ambiguous"}),
                          ("2041-07-07",{"roster_status":"unknown","market_roster_count":None}),
                          ("2041-07-08",{"capture_clock_consistent":False}),("2041-07-09",{"revision_notice_status":"located_requires_review"})):
            add(p,d,**changes)
        add(p,"2040-03-11",schema="foodcast.dpi.fixture_revision_held.v1")
        r=run(p)
        for d in ("2041-06-28","2041-06-29"):
            row=daily(r,d); self.assertEqual(row["stage"],"unresolved_version_conflict")
            self.assertTrue(row["version_conflict"]); self.assertFalse(row["physical_held_candidate"])
            self.assertIn("VERSION_CONFLICT",row["blocker_codes"])
        row=daily(r,"2041-06-30"); self.assertTrue(row["physical_held_candidate"]); self.assertEqual(len(row["receipt_ref_ids"]),2)
        for d,code in (("2041-07-01","UNIT_UNESTABLISHED"),("2041-07-02","SCOPE_INCOMPATIBLE"),("2041-07-03","SCOPE_TYPO"),
                       ("2041-07-04","DATE_CONFLICT"),("2041-07-05","METHOD_INCOMPATIBLE"),("2041-07-06","GEOMETRY_AMBIGUOUS"),
                       ("2041-07-07","ROSTER_UNKNOWN"),("2041-07-08","CAPTURE_CLOCK_UNVERIFIED"),("2041-07-09","REPORT_VERSION_HELD"),("2040-03-11","REVISED_LINK_HELD")):
            row=daily(r,d); self.assertIn(code,row["blocker_codes"]); self.assertFalse(row["physical_held_candidate"])
            self.assertFalse(row["published_time_verified"])
        self.assertIn("seek_authoritative_applicable_unit_not_blind_refetch",daily(r,"2041-07-01")["suggested_actions"])
        self.assertNotIn("candidate_bounded_plain_capture_review",daily(r,"2041-07-01")["suggested_actions"])
        q=projection(); add(q,"2041-06-28",version="one",series=(m.SERIES[0],)); add(q,"2041-06-28",version="two",series=(m.SERIES[1],))
        rr=run(q)
        for i in range(3):
            row=daily(rr,"2041-06-28",i); self.assertTrue(row["version_conflict"]); self.assertFalse(row["physical_held_candidate"])
            self.assertEqual(len(row["report_version_hashes"]),2)

    def test_05_strict_temporal_window(self):
        origin=D(333)
        self.assertEqual(INDEX[origin]["discovery_state"],"absent")
        self.assertTrue(all(INDEX[x]["discovery_state"]=="plain_link" for days in m.window_days(origin) for x in days))
        prior,target=m.window_days(origin)
        self.assertEqual(len(prior),14); self.assertEqual(len(target),7)
        self.assertNotIn(origin,prior+target)
        self.assertEqual(m.window_days("2041-01-01")[0][-1],"2040-12-31")
        self.assertEqual(m.window_days("2041-01-01")[1][0],"2041-01-02")
        self.assertEqual(m.ORIGINS[0],"2040-01-15"); self.assertEqual(m.ORIGINS[-1],"2041-10-20")
        p=projection()
        for d in prior+target: add(p,d,series=(m.SERIES[0],))
        r=run(p); w=win(r,origin)
        self.assertTrue(w["held_physical_complete"]); self.assertFalse(w["admitted_complete"]); self.assertFalse(w["pit_complete"])
        self.assertFalse(daily(r,origin)["physical_held_candidate"])
        self.assertFalse(win(r,origin,1)["held_physical_complete"])
        for d in (prior[3],target[3]):
            q=copy.deepcopy(p); q["evidence_rows"]=[x for x in q["evidence_rows"] if x["report_date"]!=d]
            w=win(run(q),origin)
            self.assertFalse(w["held_physical_complete"])
            self.assertIn(d,w["held_missing_prior"]+w["held_missing_target"])
        q=copy.deepcopy(p); row=next(x for x in q["evidence_rows"] if x["report_date"]==target[0])
        row["unit_status"]="unestablished"; repin(row,"row_id")
        self.assertFalse(win(run(q),origin)["held_physical_complete"])

    def test_06_independent_listing_oracle(self):
        # Independently pinned set arithmetic: neither production windows nor its summary
        # are used to derive expected origins. The exact generator has its own byte digest.
        excluded={2,55,111,177,250,333,399,450,600,17,415,70,71,100,200,201,280,360,361,480,520,90,136,240,370,530,145,460}
        plain=set(range(666))-excluded
        self.assertEqual({i for i,row in enumerate(json.loads(INDEX_BYTES)["calendar_rows"]) if row[1]=="plain_link"},plain)
        grid=range(14,659)
        def oracle(supported):
            return {D(i) for i in grid if (set(range(i-14,i)) | set(range(i+1,i+8))) <= supported}
        expected=oracle(plain); exclusion=oracle(plain-{300})
        self.assertEqual(len(grid),645); self.assertEqual(len(expected),235); self.assertEqual(len(exclusion),216)
        r=run(projection())
        for v in m.SERIES:
            ws=[x for x in s(r)["windows"] if x["series_id"]==v]
            self.assertEqual({x["origin"] for x in ws if x["listing_complete"]},expected)
            self.assertEqual({x["origin"] for x in ws if x["listing_minus_known_unit_complete"]},exclusion)
        self.assertEqual(s(r)["summary"]["aligned_origin_intersections"],
                         {"listing_complete":235,"listing_minus_known_unit_complete":216,
                          "held_physical_complete":0,"admitted_complete":0,"pit_complete":0})

    def test_07_precommitted_split_hold(self):
        p=projection(); r=run(p)
        self.assertEqual(s(r)["summary"]["split_status"],"NOT_PRECOMMITTED")
        split={"schema":"foodcast.dpi.archive_split_fixture.v1","precommitted_at_utc":UTC,
               "immutable_input_manifest_sha256":s(r)["semantic_input_sha256"],"cohort_ids":list(m.SERIES),
               "training_origin_start":"2040-01-15","training_origin_end":"2041-01-25",
               "validation_origin_start":"2041-02-02","validation_origin_end":"2041-03-31",
               "test_origin_start":"2041-04-08","test_origin_end":"2041-10-20",
               "minimum_history_calendar_days":365,"minimum_train_origins":180,
               "minimum_validation_origins":30,"minimum_test_origins":30,
               "minimum_gap_calendar_days":7,"prior_days":14,"future_days":7}
        r=run(p,split)
        self.assertEqual(s(r)["summary"]["split_status"],"HOLD_NO_ADMITTED_HISTORY_OR_WINDOWS")
        for v in m.SERIES:
            summary=s(r)["summary"]["per_series"][v]
            self.assertEqual(sum(x["scheduled"] for x in summary["partition_counts"].values()),645)
            self.assertEqual(summary["admitted_history_calendar_days"],0)
            self.assertEqual(sum(x["admitted_complete"] for x in summary["partition_counts"].values()),0)
        self.assertEqual(win(r,"2041-01-25")["partition"],"training")
        self.assertEqual(win(r,"2041-02-01")["partition"],"unassigned")
        self.assertEqual(win(r,"2041-02-02")["partition"],"validation")
        for key,value,code in (("validation_origin_start","2041-02-01","SPLIT_GAP"),
                               ("validation_origin_start","2041-01-25","SPLIT_GAP"),
                               ("training_origin_start","2040-01-14","SPLIT_RANGE"),
                               ("minimum_train_origins",179,"SPLIT_THRESHOLDS"),("minimum_gap_calendar_days",6,"SPLIT_THRESHOLDS"),
                               ("prior_days",13,"SPLIT_THRESHOLDS"),("cohort_ids",[m.SERIES[0]],"SPLIT_BINDING"),
                               ("precommitted_at_utc","2041-11-04T00:00:00+00:00","SPLIT_PRECOMMIT_TIME"),("immutable_input_manifest_sha256",fake("wrong"),"SPLIT_BINDING")):
            q=copy.deepcopy(split); q[key]=value
            with self.subTest(key=key,value=value),self.assertRaisesRegex(m.ReadinessError,code): run(p,q)

    def test_08_vintage_and_capture_time(self):
        self.assertEqual(m.time_pair("2041-10-27T23:59:59.0000001+00:00","2041-10-28T07:59:59.0000001+08:00"),
                         m.stamp("2041-10-27T23:59:59.0000001+00:00","+00:00"))
        for u,v in (("2041-10-27T23:59:59.0000002+00:00","2041-10-28T07:59:59.0000001+08:00"),
                    ("2041-10-27T23:59:59.0000001Z","2041-10-28T07:59:59.0000001+08:00"),
                    ("2041-02-30T00:00:00+00:00","2041-03-02T08:00:00+08:00")):
            with self.subTest(u=u),self.assertRaises(m.ReadinessError): m.time_pair(u,v)
        p=projection(); add(p,"2040-03-11",schema="foodcast.dpi.fixture_revision_held.v1")
        r=run(p); row=daily(r,"2040-03-11")
        self.assertIn("PIT_UNVERIFIED",row["blocker_codes"]); self.assertIn("VERSION_AUTHORITY_UNKNOWN",row["blocker_codes"])
        self.assertFalse(row["authoritative_current_version_verified"]); self.assertFalse(row["historical_point_in_time_verified"])
        for flag in m.FALSE_FLAGS:
            q=copy.deepcopy(p); row=q["evidence_rows"][0]; row[flag]=True; repin(row,"row_id")
            with self.subTest(flag=flag),self.assertRaisesRegex(m.ReadinessError,"HELD_FLAG_REQUIRED"): run(q)
        q=copy.deepcopy(p); ref=q["receipt_refs"][0]; ref["capture_completed_utc"]="2041-11-04T00:00:00+00:00"; ref["capture_completed_manila"]="2041-11-04T08:00:00+08:00"; repin(ref,"ref_id")
        with self.assertRaisesRegex(m.ReadinessError,"CAPTURE_AFTER_AS_OF"): run(q)
        self.assertFalse(s(r)["actual_projection_enabled"]); self.assertFalse(s(r)["issue_eligible"])

    def test_09_canonical_safety_action_totals(self):
        p=baseline(); r=run(p); q=copy.deepcopy(p); q["receipt_refs"].reverse(); q["evidence_rows"].reverse()
        rr=run(q,raw=json.dumps(q,indent=2).encode())
        self.assertEqual(m.canonical_bytes(s(r)),m.canonical_bytes(s(rr)))
        self.assertNotEqual(r["provenance"]["projection_raw_sha256"],rr["provenance"]["projection_raw_sha256"])
        self.assertEqual(r["provenance"]["semantic_sha256"],rr["provenance"]["semantic_sha256"])
        for raw,code in ((b'{"a":1,"a":2}',"DUPLICATE_JSON_KEY"),(b'{',"INVALID_JSON"),
                         (b'{"x":1.25}',"UNSUPPORTED_JSON_NUMBER"),(b'{"x":NaN}',"UNSUPPORTED_JSON_NUMBER"),
                         (b' '*(m.MAX_PROJECTION_BYTES+1),"INPUT_SIZE_OR_TYPE")):
            with self.subTest(code=code),self.assertRaisesRegex(m.ReadinessError,code): run(p,raw=raw)
        with self.assertRaisesRegex(m.ReadinessError,"INPUT_PIN_MISMATCH"): run(p,pin=fake("not-pin"))
        q=projection(); q["receipt_refs"]=[None]*(m.MAX_REFS+1)
        with self.assertRaisesRegex(m.ReadinessError,"PROJECTION_ROW_CAP"): run(q)
        q=projection(); q["evidence_rows"]=[None]*(m.MAX_ROWS+1)
        with self.assertRaisesRegex(m.ReadinessError,"PROJECTION_ROW_CAP"): run(q)
        actual={a["reason"]:a for a in s(r)["summary"]["excluded_by_reason"]}
        expected={}
        for row in s(r)["ledger"]:
            for code in row["blocker_codes"]:
                expected.setdefault(code,[]).append({"date":row["date"],"series_id":row["series_id"]})
        self.assertEqual(set(expected),set(actual))
        for code,slots in expected.items():
            self.assertEqual(actual[code]["count"],len(slots)); self.assertEqual(actual[code]["slots"],slots)
        def verify(obj,path=()):
            if isinstance(obj,dict):
                for k,v in obj.items():
                    self.assertNotIn(k,{"price","value","candidate_prevailing_transcription","actual_price","values"})
                    if k in m.FALSE_FLAGS or k in {"training_executed","model_executed","forecast_issued","db_changed","historic_average_changed","actual_projection_enabled"}: self.assertIs(v,False)
                    if k in {"admitted_complete","pit_complete"}:
                        if path and path[0]=="summary": self.assertEqual(type(v),int); self.assertEqual(v,0)
                        else: self.assertIs(v,False)
                    if k=="feature_ready_at": self.assertIsNone(v)
                    verify(v,path+(k,))
            elif isinstance(obj,list):
                for x in obj: verify(x,path+("item",))
        verify(s(r))
        self.assertEqual(s(r)["network_requests"],0)
        self.assertEqual(s(r)["summary"]["training_readiness"],"HOLD")

    def test_10_required_addendum_lineage(self):
        # A fictional addendum must never stand alone or cross dates.
        p=projection(); add(p,"2041-07-04",schema="foodcast.dpi.fixture_lineage_addendum.v1",geometry="addendum")
        with self.assertRaisesRegex(m.ReadinessError,"ADDENDUM_LINK_REQUIRED"): run(p)
        p=projection(); add(p,"2041-07-02",schema="foodcast.dpi.fixture_lineage_addendum.v1",geometry="addendum")
        with self.assertRaisesRegex(m.ReadinessError,"ADDENDUM_REF_SCOPE"): run(p)
        p=projection(); p["receipt_refs"].append(reference("2041-07-04",schema="foodcast.dpi.fixture_lineage_addendum.v1",geometry="addendum"))
        with self.assertRaisesRegex(m.ReadinessError,"ADDENDUM_LINK_REQUIRED"): run(p)
        # A valid same-source predecessor must itself have a pinned PASS review.
        p=projection(); old=add(p,"2041-07-04",schema="foodcast.dpi.fixture_lineage_predecessor.v1",review="pending",
                               positive_transcription_review_status="no_value",geometry_status="unsupported_layout")
        ref=reference("2041-07-04",schema="foodcast.dpi.fixture_lineage_addendum.v1",geometry="addendum")
        p["receipt_refs"].append(ref); p["evidence_rows"].extend(evidence(ref,o["series_id"],supersedes_diagnostic_ref=o["row_id"]) for o in old)
        with self.assertRaisesRegex(m.ReadinessError,"SUPERSESSION_CONFLICT"): run(p)
        # Non-addendum receipt cannot opt-in to supersession.
        p=projection(); old=add(p,"2041-07-04",schema="foodcast.dpi.fixture_lineage_predecessor.v1",
                               positive_transcription_review_status="no_value",geometry_status="unsupported_layout")
        ref=reference("2041-07-04",geometry="unrelated")
        p["receipt_refs"].append(ref); p["evidence_rows"].append(evidence(ref,old[0]["series_id"],supersedes_diagnostic_ref=old[0]["row_id"]))
        with self.assertRaisesRegex(m.ReadinessError,"ADDENDUM_LINK_REQUIRED"): run(p)
        # The valid fictional predecessor and addendum are both retained.
        r=run(baseline())
        self.assertEqual(len(s(r)["superseded_diagnostic_rows"]),3)
        for i in range(3):
            q=daily(r,"2041-07-04",i)
            self.assertTrue(q["physical_held_candidate"]); self.assertFalse(q["actual_source_admitted"])
            self.assertEqual(len(q["all_diagnostic_row_ids"]),2)

    def test_11_capture_not_before_manila_report_day(self):
        p=projection(); ref=reference("2041-07-11")
        ref["capture_completed_utc"]="2041-07-10T12:00:00+00:00"
        ref["capture_completed_manila"]="2041-07-10T20:00:00+08:00"
        repin(ref,"ref_id"); p["receipt_refs"].append(ref); p["evidence_rows"].extend(evidence(ref,i) for i in m.SERIES)
        with self.assertRaisesRegex(m.ReadinessError,"CAPTURE_BEFORE_REPORT_DAY"): run(p)
        # Same instant crossing UTC calendar date is valid at exact Manila midnight.
        p=projection(); ref=reference("2041-07-11")
        ref["capture_completed_utc"]="2041-07-10T16:00:00.0000000+00:00"
        ref["capture_completed_manila"]="2041-07-11T00:00:00.0000000+08:00"
        repin(ref,"ref_id"); p["receipt_refs"].append(ref); p["evidence_rows"].extend(evidence(ref,i) for i in m.SERIES)
        r=run(p); self.assertTrue(daily(r,"2041-07-11")["physical_held_candidate"])
        self.assertFalse(daily(r,"2041-07-11")["historical_point_in_time_verified"])
        p=projection(); ref=reference("2041-07-11")
        ref["capture_completed_utc"]="2041-07-10T15:59:59.9999999+00:00"
        ref["capture_completed_manila"]="2041-07-10T23:59:59.9999999+08:00"
        repin(ref,"ref_id"); p["receipt_refs"].append(ref)
        with self.assertRaisesRegex(m.ReadinessError,"CAPTURE_BEFORE_REPORT_DAY"): run(p)

    def test_12_immutable_capture_receipt_conflict(self):
        for case in ("later_clock","modified_changed","modified_missing","literal_changed"):
            p=projection(); ref1=reference("2041-07-11",geometry="one"); ref2=reference("2041-07-11",geometry="two")
            if case=="later_clock":
                ref2["capture_completed_utc"]="2041-10-28T13:00:00.7654321+00:00"
                ref2["capture_completed_manila"]="2041-10-28T21:00:00.7654321+08:00"
            elif case=="modified_changed": ref2["http_last_modified_as_reported"]="2041-10-25T12:34:00+00:00"
            elif case=="modified_missing": ref2["http_last_modified_as_reported"]=None
            else: ref2["http_last_modified_as_reported"]="2041-10-26T12:34:00.0000000+00:00"
            repin(ref2,"ref_id")
            self.assertEqual(ref1["capture_receipt_sha256"],ref2["capture_receipt_sha256"])
            p["receipt_refs"].extend([ref1,ref2]); p["evidence_rows"].extend([evidence(ref1,m.SERIES[0]),evidence(ref2,m.SERIES[0])])
            for order in (False,True):
                q=copy.deepcopy(p)
                if order: q["receipt_refs"].reverse(); q["evidence_rows"].reverse()
                with self.subTest(case=case,reversed=order),self.assertRaisesRegex(m.ReadinessError,"CAPTURE_RECEIPT_CONFLICT"): run(q)
        # Same exact immutable capture metadata can back different review refs.
        p=projection(); add(p,"2041-07-11",geometry="one"); add(p,"2041-07-11",geometry="two")
        r=run(p); self.assertTrue(daily(r,"2041-07-11")["physical_held_candidate"])
        self.assertEqual(len(daily(r,"2041-07-11")["receipt_ref_ids"]),2)
        # Separate capture receipt (different pin), same version, legitimate different observation clock.
        p=projection(); ref1=reference("2041-07-11",capture="one",geometry="one"); ref2=reference("2041-07-11",capture="two",geometry="two")
        ref2["capture_completed_utc"]="2041-10-28T13:00:00.7654321+00:00"; ref2["capture_completed_manila"]="2041-10-28T21:00:00.7654321+08:00"
        repin(ref2,"ref_id"); p["receipt_refs"].extend([ref1,ref2]); p["evidence_rows"].extend([evidence(ref1,m.SERIES[0]),evidence(ref2,m.SERIES[0])])
        self.assertTrue(daily(run(p),"2041-07-11")["physical_held_candidate"])

    def test_13_stage_consistent_evidence_actions(self):
        for reason in ("NOT_CAPTURED","PRIOR_CAPTURE_METADATA_MISSING","LISTING_ABSENT","LISTING_UNLINKED",
                       "REVISED_LINK_HELD","SUFFIX_LINK_HELD","TYPO_LINK_HELD"):
            p=projection(); add(p,"2041-06-28",unit_status="unestablished",positive_transcription_review_status="no_value",
                               hold_reasons=sorted(set(BASE_REASONS+["UNIT_UNESTABLISHED",reason])))
            with self.subTest(reason=reason),self.assertRaisesRegex(m.ReadinessError,"CAPTURED_ROW_STAGE_REASON"): run(p)
        p=projection(); add(p,"2041-06-28",unit_status="unestablished",positive_transcription_review_status="no_value",
                           hold_reasons=sorted(set(BASE_REASONS+["UNIT_UNESTABLISHED"])))
        r=run(p); d=daily(r,"2041-06-28")
        self.assertIn("seek_authoritative_applicable_unit_not_blind_refetch",d["suggested_actions"])
        self.assertNotIn("candidate_bounded_plain_capture_review",d["suggested_actions"])
        self.assertFalse(d["physical_held_candidate"]); self.assertFalse(d["model_ready"])
        self.assertIn("candidate_bounded_plain_capture_review",daily(r,"2041-06-29")["suggested_actions"])
        # Capture exists for date, missing one series diagnostic needs existing metadata, not refetch.
        p=projection(); add(p,"2041-06-28",series=(m.SERIES[0],))
        d=daily(run(p),"2041-06-28",1)
        self.assertIn("locate_existing_authorized_receipt_metadata",d["suggested_actions"])
        self.assertNotIn("candidate_bounded_plain_capture_review",d["suggested_actions"])
        # A listing-state-specific held reason is valid for its own case only.
        p=projection(); add(p,"2040-03-11",schema="foodcast.dpi.fixture_revision_held.v1",
                           unit_status="unestablished",positive_transcription_review_status="no_value",
                           hold_reasons=sorted(set(BASE_REASONS+["REVISED_LINK_HELD","UNIT_UNESTABLISHED"])))
        d=daily(run(p),"2040-03-11"); self.assertIn("REVISED_LINK_HELD",d["blocker_codes"])
        self.assertNotIn("candidate_bounded_plain_capture_review",d["suggested_actions"])

    def test_14_public_release_fake_only(self):
        self.assertEqual(m.NAMESPACE,"fixture_only_dpi_prevailing_example_v1")
        self.assertEqual(m.SERIES,("FICTIONAL RICE / A","FICTIONAL RICE / B","FICTIONAL RICE / C"))
        self.assertEqual(m.CALENDAR[0],"2040-01-01"); self.assertEqual(m.CALENDAR[-1],"2041-10-27")
        self.assertEqual(m.KNOWN_UNIT_HOLD_DATE,D(300)); self.assertEqual(m.FIXTURE_ADDENDUM_DAY,D(550))
        self.assertEqual(m.INDEX_SOURCE_SHA,hashlib.sha256(b"FOODCAST PUBLIC FICTIONAL INDEX V1").hexdigest())
        self.assertEqual(m.INDEX_RECEIPT_SHA,hashlib.sha256(b"FOODCAST PUBLIC FICTIONAL RECEIPT V1").hexdigest())
        self.assertEqual(m.INDEX_SHA,FIXTURE_SHA)
        self.assertEqual(m.EXPECTED_STATES,{"plain_link":638,"absent":9,"unlinked_date":2,
            "held_revision":10,"held_suffix":5,"held_label_typo_or_range":2})
        self.assertTrue(all(row["fixture_href"] is None or row["fixture_href"].startswith("https://fixtures.invalid/dpi/") for row in INDEX.values()))
        good=INDEX[D(544)]["fixture_href"]
        for url in ("https://example.com/dpi/"+D(544)+".pdf",
                    "http://fixtures.invalid/dpi/"+D(544)+".pdf",
                    "https://fixtures.invalid.evil/dpi/"+D(544)+".pdf",
                    "https://fixtures.invalid@other.invalid/dpi/"+D(544)+".pdf",
                    good+"?redirect=1",good+"#fragment",good.replace("/dpi/","/dpi/../"),
                    good.replace("/dpi/","/dpi//"),good.replace("/dpi/","/dpi/%2e%2e/"),
                    good.replace(".pdf",".PDF"),good+"\r\n"):
            with self.subTest(url=url):
                self.assertFalse(m.valid_url(url))
                p=projection(); add(p,D(544)); ref=p["receipt_refs"][0]
                ref["source_url"]=url; repin(ref,"ref_id")
                with self.assertRaisesRegex(m.ReadinessError,"RECEIPT_LINK_DATE"): run(p)
        self.assertTrue(m.valid_url(good))
        q=make_index(); q["calendar_rows"][0][4]="Valid-looking altered fictional label"
        raw=json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
        with self.assertRaisesRegex(m.ReadinessError,"FROZEN_INDEX_REQUIRED"): m.parse_inventory(raw,hashlib.sha256(raw).hexdigest())
        with self.assertRaisesRegex(m.ReadinessError,"FROZEN_INDEX_REQUIRED"): m.validate_inventory(q)
        # No schema or mode outside the closed synthetic set is accepted.
        for label in ("real_source_review.v1","unknown_fixture_schema.v2"):
            p=projection(); add(p,D(544)); ref=p["receipt_refs"][0]
            ref["receipt_schema"]=label; repin(ref,"ref_id")
            with self.assertRaisesRegex(m.ReadinessError,"RECEIPT_SCHEMA"): run(p)
        for flag in ("actual_source_admitted","model_ready","point_in_time_available"):
            q=make_index(); q[flag]=True
            with self.assertRaisesRegex(m.ReadinessError,"INDEX_AUTHORITY"): m.validate_inventory(q)
        for name in ("actual_observation","price","value","receipt_body","credentials","private_path"):
            q=projection(); q[name]="fictional rejected field"
            with self.assertRaisesRegex(m.ReadinessError,"PROJECTION_SCHEMA"): run(q)
        r=s(run(baseline()))
        self.assertIs(r["fixture_only"],True)
        self.assertIs(r["actual_projection_enabled"],False)
        self.assertEqual(r["summary"]["training_readiness"],"HOLD")
        self.assertEqual(r["summary"]["aligned_origin_intersections"]["admitted_complete"],0)
        self.assertEqual(r["summary"]["aligned_origin_intersections"]["pit_complete"],0)
        for series in m.SERIES:
            s0=r["summary"]["per_series"][series]
            self.assertEqual((s0["admitted_dates"],s0["pit_ready_dates"],s0["admitted_complete_origins"],s0["pit_complete_origins"]),(0,0,0,0))
        self.assertTrue(all(row["actual_source_admitted"] is False and row["feature_ready_at"] is None for row in r["ledger"]))
        self.assertTrue(all(w["admitted_complete"] is False and w["pit_complete"] is False and w["issue_eligible"] is False for w in r["windows"]))

    def test_15_closed_fixture_digest_provenance(self):
        day=D(544); other=D(545)
        allowed_pdf_capture=("a","one","two")
        allowed_geometry_review=("a","addendum","new","first","one","two","unrelated")
        # Independent namespaced preimage formula, never a source digest.
        for role, labels in (("pdf",allowed_pdf_capture),("capture",allowed_pdf_capture),
                             ("geometry",allowed_geometry_review),("review",allowed_geometry_review)):
            for label in labels:
                want=hashlib.sha256(("FOODCAST PUBLIC FICTIONAL EVIDENCE V1:"+
                                     "|".join((role,day,label))).encode("ascii")).hexdigest()
                self.assertEqual(m.fixture_digest(role,day,label),want)
                self.assertEqual(want,fake(role,day,label))
        for role,d0,label in (("unknown",day,"a"),("pdf",day,"unlisted"),("capture",D(666),"a"),
                             ("geometry",None,"a"),(True,day,"a"),("review",day,False)):
            with self.subTest(role=role,d0=d0,label=label),self.assertRaisesRegex(m.ReadinessError,"FIXTURE_DIGEST_REQUIRED"):
                m.fixture_digest(role,d0,label)

        def with_ref_change(p, field, value):
            ref=p["receipt_refs"][0]; ref[field]=value; repin(ref,"ref_id")
            for row in p["evidence_rows"]:
                row["receipt_ref_id"]=ref["ref_id"]
                if field=="pdf_sha256": row["pdf_sha256"]=value
                repin(row,"row_id")
            return p

        # All four foreign digests are syntactically valid but not in the closed
        # role/day/label namespace. Also reject a valid fixture preimage when its
        # role, day, label or reviewer/geometry binding does not match.
        for field, role, foreign, wrong_role in (
            ("pdf_sha256","pdf","f"*64,"capture"),
            ("capture_receipt_sha256","capture","e"*64,"pdf"),
            ("geometry_receipt_sha256","geometry","d"*64,"review"),
            ("independent_review_ref_sha256","review","c"*64,"geometry")):
            for case,value in (("foreign",foreign),("date",fake(role,other,"a")),
                              ("role",fake(wrong_role,day,"a")),("label",fake(role,day,"unlisted"))):
                p=projection(); add(p,day)
                with self.subTest(field=field,case=case),self.assertRaisesRegex(m.ReadinessError,"FIXTURE_DIGEST_REQUIRED"):
                    run(with_ref_change(p,field,value))
        for field,value in (("geometry_receipt_sha256",fake("geometry",day,"one")),
                            ("independent_review_ref_sha256",fake("review",day,"two"))):
            p=projection(); add(p,day)
            with self.subTest(field=field),self.assertRaisesRegex(m.ReadinessError,"FIXTURE_DIGEST_REQUIRED"):
                run(with_ref_change(p,field,value))
        for field,code in (("pdf_sha256","RECEIPT_HASH"),("capture_receipt_sha256","RECEIPT_HASH"),
                           ("geometry_receipt_sha256","GEOMETRY_REF"),("independent_review_ref_sha256","REVIEW_REF")):
            p=projection(); add(p,day)
            with self.subTest(field=field),self.assertRaisesRegex(m.ReadinessError,code):
                run(with_ref_change(p,field,"not-a-hash"))
        # A valid fixture digest in a mismatched row cannot supersede the pin.
        p=projection(); add(p,day); row=p["evidence_rows"][0]
        row["pdf_sha256"]=fake("pdf",day,"two"); repin(row,"row_id")
        with self.assertRaisesRegex(m.ReadinessError,"ROW_REF_BINDING"): run(p)

        # Closed, correctly bound fake variants, pending review and capture-only
        # stay usable solely as fictional diagnostics, never actual admission.
        for label in allowed_geometry_review:
            p=projection(); add(p,day,version="one",capture="two",geometry=label)
            q=daily(run(p),day)
            self.assertTrue(q["physical_held_candidate"]); self.assertFalse(q["actual_source_admitted"])
            self.assertFalse(q["historical_point_in_time_verified"])
        p=projection(); capture_only(p,day)
        q=daily(run(p),day)
        self.assertEqual(q["stage"],"captured_held"); self.assertFalse(q["physical_held_candidate"])
        p=projection(); add(p,day,review="pending",positive_transcription_review_status="candidate_held_unreviewed")
        q=daily(run(p),day)
        self.assertEqual(q["stage"],"geometry_held_unreviewed"); self.assertFalse(q["physical_held_candidate"])
        p=projection(); add(p,day,geometry="one"); add(p,day,geometry="two")
        r=s(run(p)); self.assertTrue(daily({"semantic":r},day)["physical_held_candidate"])
        self.assertFalse(r["actual_source_admitted"]);self.assertFalse(r["model_ready"])
        self.assertFalse(r["forecast_issued"]);self.assertEqual(r["summary"]["training_readiness"],"HOLD")
        self.assertEqual(r["summary"]["aligned_origin_intersections"]["admitted_complete"],0)
        self.assertEqual(r["summary"]["aligned_origin_intersections"]["pit_complete"],0)

if __name__=="__main__": unittest.main()
