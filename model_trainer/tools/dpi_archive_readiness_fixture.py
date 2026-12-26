"""Fixture-only, value-free FOODCAST DPI readiness ledger.

Every date, identity, URL, listing, receipt and evidence record is fictional.
The 2040+ dates are reserved artificial fixture dates, not actual or future
prospective origins. There is no network, PDF, model, database, ingestion,
admission or forecasting entry point. Only the single exact artificial listing
profile and its fictional projections are supported.
"""
from __future__ import annotations
import collections
import datetime as dt
import hashlib
import json
import re

# Digests pin artificial JSON and namespaced fictional labels, never real receipts.
INDEX_SHA = "48920ccfd33e7718dd851114ab61da63533f0f829002cd90dc55920b52ff50b6"
INDEX_SOURCE_SHA = "8f9b865dce4ea5bb4f33f49135f8c96810d5b63df649bcaee4b6450c3d05b251"
INDEX_RECEIPT_SHA = "cd003a0dca7a76e92063df8afde8145c9b428658e70c625e10092b36e3fc86c7"
INDEX_COMPLETED_MANILA = "2041-10-28T01:23:45.1234567+08:00"
NAMESPACE = "fixture_only_dpi_prevailing_example_v1"
SERIES = ("FICTIONAL RICE / A", "FICTIONAL RICE / B", "FICTIONAL RICE / C")
START, END = dt.date(2040, 1, 1), dt.date(2041, 10, 27)
CALENDAR = tuple((START + dt.timedelta(days=i)).isoformat() for i in range(666))
ORIGINS = CALENDAR[14:-7]
KNOWN_UNIT_HOLD_DATE = "2040-10-27"
FIXTURE_ADDENDUM_DAY = "2041-07-04"
EXPECTED_STATES = {
    "plain_link": 638, "held_revision": 10, "held_suffix": 5,
    "held_label_typo_or_range": 2, "unlinked_date": 2, "absent": 9,
}
COLUMNS = (
    "calendar_date", "discovery_state", "exact_index_section",
    "table_row_position_including_header", "literal_date_label",
    "filename_date_hint", "advertised_size_label", "fixture_href",
    "fixture_capture_status", "fixture_discovery_candidate_not_model_ready",
)
INDEX_KEYS = frozenset(("schema", "columns", "calendar_rows", "index_completed_manila",
                        "index_sha256", "receipt_sha256", "network_requests",
                        "actual_source_admitted", "model_ready", "point_in_time_available"))
PROJECTION_KEYS = frozenset(("schema", "mode", "as_of_utc", "as_of_manila",
    "inventory_sha256", "namespace", "series_ids", "receipt_refs", "evidence_rows",
    "external_admission_refs"))
REF_KEYS = frozenset(("ref_id", "receipt_schema", "report_date", "source_url",
    "pdf_sha256", "capture_receipt_sha256", "geometry_receipt_sha256",
    "independent_review_ref_sha256", "independent_review_state",
    "capture_completed_utc", "capture_completed_manila", "http_last_modified_as_reported"))
FALSE_FLAGS = (
    "actual_source_admitted", "source_authenticated", "identity_authenticated",
    "time_authenticated", "model_ready", "issue_eligible", "published_time_verified",
    "historical_point_in_time_verified", "actual_observation_time_verified",
    "revision_publication_time_verified", "authoritative_current_version_verified",
    "prior_original_compared", "revision_chain_authenticated",
)
ROW_KEYS = frozenset(("row_id", "receipt_ref_id", "report_date", "series_id",
    "pdf_sha256", "source_url", "listing_state", "date_status", "geometry_status",
    "method_status", "scope_status", "unit_status", "roster_status", "market_roster_count",
    "positive_transcription_review_status", "revision_notice_status", "prior_version_delta",
    "capture_clock_consistent", "feature_ready_at", "hold_reasons",
    "supersedes_diagnostic_ref", *FALSE_FLAGS))
SPLIT_KEYS = frozenset(("schema", "precommitted_at_utc", "immutable_input_manifest_sha256",
    "cohort_ids", "training_origin_start", "training_origin_end",
    "validation_origin_start", "validation_origin_end", "test_origin_start", "test_origin_end",
    "minimum_history_calendar_days", "minimum_train_origins", "minimum_validation_origins",
    "minimum_test_origins", "minimum_gap_calendar_days", "prior_days", "future_days"))
RECEIPT_SCHEMAS = frozenset((
    "foodcast.dpi.fixture_held_review.v1",
    "foodcast.dpi.fixture_lineage_predecessor.v1",
    "foodcast.dpi.fixture_lineage_addendum.v1",
    "foodcast.dpi.fixture_revision_held.v1",
    "foodcast.dpi.fixture_capture_metadata.v1",
))
CAPTURE_ONLY_SCHEMAS = frozenset(("foodcast.dpi.fixture_capture_metadata.v1",))
ENUMS = {
    "date_status": frozenset(("exact_calendar_date", "printed_date_conflict", "unverified")),
    "geometry_status": frozenset(("exact_locators", "unsupported_layout", "ambiguous", "unverified")),
    "method_status": frozenset(("arithmetic_mean_printed", "incompatible", "unverified")),
    "scope_status": frozenset(("ncr_selected_wet_markets", "mixed_supermarkets", "typo_unresolved",
                               "incompatible", "unverified")),
    "unit_status": frozenset(("PHP/kg", "unestablished", "incompatible", "unverified")),
    "roster_status": frozenset(("printed_ordinals", "unknown", "ambiguous")),
    "positive_transcription_review_status": frozenset(("not_checked", "no_value",
        "candidate_held_unreviewed", "independently_reviewed_held")),
    "revision_notice_status": frozenset(("not_checked", "not_located_bounded",
                                         "located_requires_review", "unknown")),
}
REASONS = frozenset((
    "LISTING_ABSENT", "LISTING_UNLINKED", "REVISED_LINK_HELD", "SUFFIX_LINK_HELD",
    "TYPO_LINK_HELD", "NOT_CAPTURED", "PRIOR_CAPTURE_METADATA_MISSING",
    "GEOMETRY_PENDING", "INDEPENDENT_REVIEW_PENDING", "NO_HELD_TRANSCRIPTION",
    "UNIT_UNESTABLISHED", "UNIT_INCOMPATIBLE", "SCOPE_INCOMPATIBLE", "SCOPE_TYPO",
    "DATE_CONFLICT", "DATE_UNVERIFIED", "GEOMETRY_UNSUPPORTED", "GEOMETRY_AMBIGUOUS",
    "METHOD_INCOMPATIBLE", "METHOD_UNVERIFIED", "ROSTER_UNKNOWN", "ROSTER_AMBIGUOUS",
    "CAPTURE_CLOCK_UNVERIFIED", "VERSION_CONFLICT", "VERSION_AUTHORITY_UNKNOWN",
    "PIT_UNVERIFIED", "EXTERNAL_ADMISSION_REQUIRED", "SOURCE_VALUE_MISSING",
    "SOURCE_VALUE_NONPOSITIVE", "SOURCE_VALUE_MALFORMED", "REPORT_VERSION_HELD",
))
# These do not invalidate an independently reviewed physical candidate, but
# still prevent its actual admission, version authority and PIT use.
PHYSICAL_NONBLOCKING = frozenset(("VERSION_AUTHORITY_UNKNOWN", "PIT_UNVERIFIED",
                                  "EXTERNAL_ADMISSION_REQUIRED"))
ACTION = {
    "LISTING_ABSENT": "keep_gap_no_substitute", "LISTING_UNLINKED": "keep_gap_no_substitute",
    "NOT_CAPTURED": "candidate_bounded_plain_capture_review",
    "PRIOR_CAPTURE_METADATA_MISSING": "locate_existing_authorized_receipt_metadata",
    "GEOMETRY_PENDING": "review_same_pinned_bytes",
    "INDEPENDENT_REVIEW_PENDING": "independent_review_pending",
    "GEOMETRY_UNSUPPORTED": "review_same_pinned_bytes",
    "GEOMETRY_AMBIGUOUS": "review_same_pinned_bytes",
    "UNIT_UNESTABLISHED": "seek_authoritative_applicable_unit_not_blind_refetch",
    "UNIT_INCOMPATIBLE": "hold_incompatible_unit",
    "SCOPE_INCOMPATIBLE": "hold_incompatible_scope",
    "SCOPE_TYPO": "hold_scope_no_fuzzy_alias",
    "DATE_CONFLICT": "hold_body_date_conflict_no_substitution",
    "DATE_UNVERIFIED": "review_exact_report_date",
    "REVISED_LINK_HELD": "separate_authority_adjudication_no_new_revised_fetch",
    "SUFFIX_LINK_HELD": "separate_version_adjudication_hold",
    "TYPO_LINK_HELD": "separate_identity_adjudication_hold",
    "VERSION_CONFLICT": "separate_authoritative_version_selection_hold",
    "REPORT_VERSION_HELD": "separate_authoritative_version_selection_hold",
    "VERSION_AUTHORITY_UNKNOWN": "external_version_authority_required",
    "PIT_UNVERIFIED": "publication_time_evidence_required_not_historic_reconstruction",
    "EXTERNAL_ADMISSION_REQUIRED": "external_admission_protocol_required",
}
MAX_INDEX_BYTES = 512 * 1024
MAX_PROJECTION_BYTES = 8 * 1024 * 1024
MAX_REFS = 2000
MAX_ROWS = 6000
MAX_REASONS = 32
MAX_STRING = 512
HEX = re.compile(r"[0-9a-f]{64}\Z")
DAY_RE = re.compile(r"\d{4}-\d{2}-\d{2}\Z", re.ASCII)
STAMP_RE = re.compile(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,7}))?(\+00:00|\+08:00)\Z", re.ASCII)
URL_RE = re.compile(r"https://fixtures\.invalid/dpi/[0-9]{4}-[0-9]{2}-[0-9]{2}(?:-revision|-suffix|-ambiguous)?\.pdf\Z", re.ASCII)


class ReadinessError(ValueError):
    """Only stable constant codes are exposed, never source payload text."""


def req(ok, code):
    if not ok:
        raise ReadinessError(code)


def canonical_bytes(obj):
    try:
        return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (ValueError, TypeError, UnicodeError, RecursionError):
        raise ReadinessError("NONCANONICAL_JSON") from None


def digest(data):
    return hashlib.sha256(data).hexdigest()


def obj_digest(obj):
    return digest(canonical_bytes(obj))


def hex_pin(value):
    return type(value) is str and bool(HEX.fullmatch(value))


def exact_keys(obj, keys, code):
    req(type(obj) is dict and set(obj) == keys, code)


def literal_bool(value, expected, code):
    req(type(value) is bool and value is expected, code)


def valid_text(s, limit=MAX_STRING):
    return type(s) is str and 0 < len(s) <= limit and not any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in s)


def valid_url(s):
    return valid_text(s) and URL_RE.fullmatch(s) is not None and ".." not in s and "//" not in s[8:]


def day(s):
    req(type(s) is str and DAY_RE.fullmatch(s) is not None, "DATE_FORMAT")
    try:
        result = dt.date.fromisoformat(s)
    except ValueError:
        raise ReadinessError("DATE_FORMAT") from None
    req(result.isoformat() == s, "DATE_FORMAT")
    return result


def stamp(value, offset):
    """Integer 100ns ticks; no float/microsecond truncation of .NET seventh digit."""
    req(type(value) is str and len(value) <= 40, "STAMP_FORMAT")
    match = STAMP_RE.fullmatch(value)
    req(match is not None and match[6] == offset, "STAMP_OFFSET")
    d = day(match[1])
    hh, mm, ss = map(int, match.group(2, 3, 4))
    req(hh < 24 and mm < 60 and ss < 60, "STAMP_FORMAT")
    secs = d.toordinal()*86400 + hh*3600 + mm*60 + ss - (28800 if offset == "+08:00" else 0)
    return secs*10_000_000 + int((match[5] or "").ljust(7, "0"))


def time_pair(utc, manila):
    a, b = stamp(utc, "+00:00"), stamp(manila, "+08:00")
    req(a == b, "STAMP_INSTANT_MISMATCH")
    return a


def _duplicate_keys(pairs):
    out = {}
    for key, val in pairs:
        req(key not in out, "DUPLICATE_JSON_KEY")
        out[key] = val
    return out


def _no_number(_):
    raise ReadinessError("UNSUPPORTED_JSON_NUMBER")


def parse_bytes(raw, expected, limit):
    req(type(raw) is bytes and len(raw) <= limit, "INPUT_SIZE_OR_TYPE")
    req(hex_pin(expected) and digest(raw) == expected, "INPUT_PIN_MISMATCH")
    try:
        return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=_duplicate_keys,
                          parse_float=_no_number, parse_constant=_no_number)
    except ReadinessError:
        raise
    except (UnicodeError, ValueError, TypeError, RecursionError):
        raise ReadinessError("INVALID_JSON") from None


def validate_inventory(obj):
    exact_keys(obj, INDEX_KEYS, "INDEX_SCHEMA")
    req(obj["schema"] == "foodcast.dpi.fixture_listing_inventory.v1" and
        obj["columns"] == list(COLUMNS) and obj["index_sha256"] == INDEX_SOURCE_SHA and
        obj["receipt_sha256"] == INDEX_RECEIPT_SHA and
        obj["index_completed_manila"] == INDEX_COMPLETED_MANILA,
        "INDEX_SCHEMA")
    stamp(obj["index_completed_manila"], "+08:00")
    literal_bool(obj["actual_source_admitted"], False, "INDEX_AUTHORITY")
    literal_bool(obj["model_ready"], False, "INDEX_AUTHORITY")
    literal_bool(obj["point_in_time_available"], False, "INDEX_AUTHORITY")
    req(type(obj["network_requests"]) is int and obj["network_requests"] == 0, "INDEX_AUTHORITY")
    rows = obj["calendar_rows"]
    req(type(rows) is list and len(rows) == 666, "INDEX_DENOMINATOR")
    inventory = {}
    urls = set()
    row_ids = set()
    counts = collections.Counter()
    for i, row in enumerate(rows):
        req(type(row) is list and len(row) == len(COLUMNS), "INDEX_ROW_SHAPE")
        date, state, section, pos, label, hint, size, url, pilot, eligible = row
        req(type(date) is str and date == CALENDAR[i], "INDEX_CALENDAR")
        req(type(state) is str and state in EXPECTED_STATES, "INDEX_STATE")
        req(type(pilot) is str and pilot in ("fixture_not_observed", "fixture_preobserved_held"), "INDEX_PILOT_STATE")
        if state == "absent":
            req(all(x is None for x in (section, pos, label, hint, size, url)) and pilot == "fixture_not_observed", "INDEX_ABSENT_METADATA")
        else:
            req(section == f"{date[:4]} Synthetic Daily Price Index" and type(pos) is int and pos > 0 and
                (section, pos) not in row_ids and valid_text(label) and valid_text(size), "INDEX_LISTING_METADATA")
            row_ids.add((section, pos))
            if state == "unlinked_date":
                req(url is None and hint is None, "INDEX_UNLINKED_METADATA")
            else:
                req(valid_url(url) and url not in urls and hint == date, "INDEX_LINK_METADATA")
                urls.add(url)
        literal_bool(eligible, state == "plain_link" and pilot == "fixture_not_observed", "INDEX_ELIGIBLE_FLAG")
        counts[state] += 1
        inventory[date] = dict(zip(COLUMNS, row))
    req(dict(counts) == EXPECTED_STATES, "INDEX_STATE_COUNTS")
    req(obj_digest(obj) == INDEX_SHA, "FROZEN_INDEX_REQUIRED")
    return inventory


def parse_inventory(raw, pin):
    req(pin == INDEX_SHA, "FROZEN_INDEX_REQUIRED")
    return validate_inventory(parse_bytes(raw, pin, MAX_INDEX_BYTES))


def keyed_id(row, key):
    return obj_digest({k: v for k, v in row.items() if k != key})


# Only these closed synthetic digest preimages are allowed. A valid-looking
# 64-hex hash by itself is not fixture provenance. No real hash denylist exists.
def _fixture_digest_labels(role):
    if role in ("pdf", "capture"):
        return ("a", "one", "two")
    if role in ("geometry", "review"):
        return ("a", "addendum", "new", "first", "one", "two", "unrelated")
    raise ReadinessError("FIXTURE_DIGEST_REQUIRED")


def fixture_digest(role, date, label):
    """Return a deterministic hash only for a closed fabricated role/day/label."""
    req(type(role) is str and type(date) is str and date in CALENDAR and
        type(label) is str and label in _fixture_digest_labels(role), "FIXTURE_DIGEST_REQUIRED")
    return digest(("FOODCAST PUBLIC FICTIONAL EVIDENCE V1:"+
                   "|".join((role, date, label))).encode("ascii"))


def _fixture_digest_label(role, date, value):
    matches = [label for label in _fixture_digest_labels(role)
               if value == fixture_digest(role, date, label)]
    req(len(matches) == 1, "FIXTURE_DIGEST_REQUIRED")
    return matches[0]


def validate_projection(obj, inventory):
    exact_keys(obj, PROJECTION_KEYS, "PROJECTION_SCHEMA")
    req(obj["schema"] == "foodcast.dpi.fixture_metadata_projection.v1" and
        obj["mode"] == "fictional_metadata_fixture" and
        obj["inventory_sha256"] == INDEX_SHA and obj["namespace"] == NAMESPACE and
        obj["series_ids"] == list(SERIES), "FIXTURE_MODE_REQUIRED")
    req(type(obj["external_admission_refs"]) is list and not obj["external_admission_refs"], "EXTERNAL_ADMISSION_FORBIDDEN")
    as_of = time_pair(obj["as_of_utc"], obj["as_of_manila"])
    req(as_of >= stamp(INDEX_COMPLETED_MANILA, "+08:00"), "SNAPSHOT_BEFORE_INDEX")
    refs_list, rows_list = obj["receipt_refs"], obj["evidence_rows"]
    req(type(refs_list) is list and len(refs_list) <= MAX_REFS and
        type(rows_list) is list and len(rows_list) <= MAX_ROWS, "PROJECTION_ROW_CAP")
    refs, rows = {}, {}
    capture_assertions = {}
    for ref in refs_list:
        exact_keys(ref, REF_KEYS, "RECEIPT_REF_SCHEMA")
        req(hex_pin(ref["ref_id"]) and keyed_id(ref, "ref_id") == ref["ref_id"], "RECEIPT_REF_PIN")
        req(type(ref["receipt_schema"]) is str and ref["receipt_schema"] in RECEIPT_SCHEMAS, "RECEIPT_SCHEMA")
        date = ref["report_date"]
        req(type(date) is str and date in inventory and valid_url(ref["source_url"]) and
            inventory[date]["fixture_href"] == ref["source_url"], "RECEIPT_LINK_DATE")
        req(hex_pin(ref["pdf_sha256"]) and hex_pin(ref["capture_receipt_sha256"]), "RECEIPT_HASH")
        _fixture_digest_label("pdf", date, ref["pdf_sha256"])
        _fixture_digest_label("capture", date, ref["capture_receipt_sha256"])
        state = ref["independent_review_state"]
        req(type(state) is str and state in ("pending", "passed", "held"), "REVIEW_STATE")
        geometry = ref["geometry_receipt_sha256"]
        review = ref["independent_review_ref_sha256"]
        req(geometry is None or hex_pin(geometry), "GEOMETRY_REF")
        req(review is None or hex_pin(review), "REVIEW_REF")
        if geometry is not None:
            geometry_label = _fixture_digest_label("geometry", date, geometry)
            if review is not None:
                req(review == fixture_digest("review", date, geometry_label), "FIXTURE_DIGEST_REQUIRED")
        if geometry is None:
            req(state == "pending" and review is None and ref["receipt_schema"] in CAPTURE_ONLY_SCHEMAS, "CAPTURE_ONLY_REF")
        else:
            req(ref["receipt_schema"] not in CAPTURE_ONLY_SCHEMAS and
                ((state == "pending" and review is None) or (state in ("passed", "held") and review is not None)), "GEOMETRY_REVIEW_REF")
        req(time_pair(ref["capture_completed_utc"], ref["capture_completed_manila"]) <= as_of, "CAPTURE_AFTER_AS_OF")
        req(ref["capture_completed_manila"][:10] >= date, "CAPTURE_BEFORE_REPORT_DAY")
        if ref["http_last_modified_as_reported"] is not None:
            stamp(ref["http_last_modified_as_reported"], "+00:00")
        # A single pinned receipt cannot assert different recorded values for
        # the same source-version slot. Different independently captured
        # receipt pins may record different capture clocks/HTTP metadata.
        capture_key = (ref["capture_receipt_sha256"], ref["source_url"], ref["pdf_sha256"], date)
        capture_assertion = (ref["capture_completed_utc"], ref["capture_completed_manila"], ref["http_last_modified_as_reported"])
        req(capture_key not in capture_assertions or capture_assertions[capture_key] == capture_assertion,
            "CAPTURE_RECEIPT_CONFLICT")
        capture_assertions[capture_key] = capture_assertion
        if ref["receipt_schema"] == "foodcast.dpi.fixture_lineage_addendum.v1":
            req(date == FIXTURE_ADDENDUM_DAY and geometry is not None and state == "passed" and review is not None,
                "ADDENDUM_REF_SCOPE")
        if ref["ref_id"] in refs:
            req(canonical_bytes(refs[ref["ref_id"]]) == canonical_bytes(ref), "DUPLICATE_REF_CONFLICT")
        refs[ref["ref_id"]] = ref

    for row in rows_list:
        exact_keys(row, ROW_KEYS, "EVIDENCE_ROW_SCHEMA")
        req(hex_pin(row["row_id"]) and keyed_id(row, "row_id") == row["row_id"], "EVIDENCE_ROW_PIN")
        ref_id = row["receipt_ref_id"]
        req(hex_pin(ref_id) and ref_id in refs, "EVIDENCE_UNKNOWN_REF")
        ref = refs[ref_id]
        date, series = row["report_date"], row["series_id"]
        req(type(series) is str and series in SERIES and type(date) is str and date in inventory, "SERIES_DATE")
        req(row["report_date"] == ref["report_date"] and row["source_url"] == ref["source_url"] and
            row["pdf_sha256"] == ref["pdf_sha256"] and row["listing_state"] == inventory[date]["discovery_state"], "ROW_REF_BINDING")
        for name, allowed in ENUMS.items():
            req(type(row[name]) is str and row[name] in allowed, "EVIDENCE_ENUM")
        req(row["prior_version_delta"] == "unknown", "VERSION_AUTHORITY_FORBIDDEN")
        for name in FALSE_FLAGS:
            literal_bool(row[name], False, "HELD_FLAG_REQUIRED")
        req(type(row["capture_clock_consistent"]) is bool and row["feature_ready_at"] is None, "HELD_CLOCK_OR_FEATURE_FLAG")
        roster = row["market_roster_count"]
        req((row["roster_status"] == "printed_ordinals" and type(roster) is int and 1 <= roster <= 1000) or
            (row["roster_status"] != "printed_ordinals" and roster is None), "ROSTER_COUNT")
        reasons = row["hold_reasons"]
        req(type(reasons) is list and len(reasons) <= MAX_REASONS and
            all(type(r) is str and r in REASONS for r in reasons), "HOLD_REASON_ENUM")
        req(reasons == sorted(set(reasons)), "HOLD_REASON_CANONICAL")
        # Listing and missing-capture reasons are ledger-derived, not freely
        # projected status labels; a row already bound to a capture cannot
        # request re-acquisition or claim no listing/capture exists.
        req(not (set(reasons) & {"NOT_CAPTURED", "PRIOR_CAPTURE_METADATA_MISSING",
                                 "LISTING_ABSENT", "LISTING_UNLINKED"}), "CAPTURED_ROW_STAGE_REASON")
        listing_reasons = {"REVISED_LINK_HELD":"held_revision", "SUFFIX_LINK_HELD":"held_suffix",
                           "TYPO_LINK_HELD":"held_label_typo_or_range"}
        req(all(reason not in reasons or row["listing_state"] == state for reason,state in listing_reasons.items()),
            "CAPTURED_ROW_STAGE_REASON")
        positive = row["positive_transcription_review_status"]
        if ref["geometry_receipt_sha256"] is None:
            req(positive == "not_checked" and row["date_status"] == "unverified" and
                row["geometry_status"] == "unverified" and row["method_status"] == "unverified" and
                row["scope_status"] == "unverified" and row["unit_status"] == "unverified" and
                row["roster_status"] == "unknown" and row["revision_notice_status"] == "not_checked" and
                row["supersedes_diagnostic_ref"] is None, "CAPTURE_ONLY_ROW")
        else:
            req(positive != "not_checked", "GEOMETRY_ROW_STATUS")
        if positive == "independently_reviewed_held":
            req(ref["independent_review_state"] == "passed" and ref["independent_review_ref_sha256"] is not None, "POSITIVE_REVIEW_REQUIRED")
        is_addendum = ref["receipt_schema"] == "foodcast.dpi.fixture_lineage_addendum.v1"
        req(is_addendum == (row["supersedes_diagnostic_ref"] is not None), "ADDENDUM_LINK_REQUIRED")
        if row["supersedes_diagnostic_ref"] is not None:
            req(hex_pin(row["supersedes_diagnostic_ref"]), "SUPERSESSION_REF")
        if row["row_id"] in rows:
            req(canonical_bytes(rows[row["row_id"]]) == canonical_bytes(row), "DUPLICATE_ROW_CONFLICT")
        rows[row["row_id"]] = row

    # Addendum only changes held diagnostic metadata, never source version or
    # actual admission. A malformed or competing supersession is a hold error.
    superseded = {}
    linked_addendum_refs = set()
    for new in rows.values():
        target = new["supersedes_diagnostic_ref"]
        if target is None:
            continue
        req(target in rows and target not in superseded and target != new["row_id"], "SUPERSESSION_CONFLICT")
        old = rows[target]
        nr, orf = refs[new["receipt_ref_id"]], refs[old["receipt_ref_id"]]
        req(old["supersedes_diagnostic_ref"] is None and
            new["report_date"] == old["report_date"] == FIXTURE_ADDENDUM_DAY and
            new["series_id"] == old["series_id"] and new["pdf_sha256"] == old["pdf_sha256"] and
            new["source_url"] == old["source_url"] and nr["capture_receipt_sha256"] == orf["capture_receipt_sha256"] and
            orf["receipt_schema"] == "foodcast.dpi.fixture_lineage_predecessor.v1" and
            nr["receipt_schema"] == "foodcast.dpi.fixture_lineage_addendum.v1" and
            nr["geometry_receipt_sha256"] != orf["geometry_receipt_sha256"] and
            nr["independent_review_state"] == orf["independent_review_state"] == "passed" and
            nr["independent_review_ref_sha256"] is not None and orf["independent_review_ref_sha256"] is not None and
            old["positive_transcription_review_status"] == "no_value" and
            old["geometry_status"] == "unsupported_layout" and
            new["positive_transcription_review_status"] == "independently_reviewed_held",
            "SUPERSESSION_CONFLICT")
        superseded[target] = new["row_id"]
        linked_addendum_refs.add(new["receipt_ref_id"])
    req(linked_addendum_refs == {k for k,r in refs.items() if r["receipt_schema"] == "foodcast.dpi.fixture_lineage_addendum.v1"},
        "ADDENDUM_LINK_REQUIRED")

    # Canonical relevance records all sources without giving an upstream hash
    # or fixture status any authority to admit an observation.
    canonical = {**obj, "receipt_refs": [refs[k] for k in sorted(refs)],
                 "evidence_rows": [rows[k] for k in sorted(rows)]}
    return canonical, refs, rows, superseded, as_of


def empirical_reasons(row, ref):
    reasons = set(row["hold_reasons"])
    if not row["capture_clock_consistent"]:
        reasons.add("CAPTURE_CLOCK_UNVERIFIED")
    if row["revision_notice_status"] == "located_requires_review":
        reasons.add("REPORT_VERSION_HELD")
    if ref["geometry_receipt_sha256"] is None:
        reasons.add("GEOMETRY_PENDING")
    if ref["independent_review_state"] != "passed":
        reasons.add("INDEPENDENT_REVIEW_PENDING")
    if row["positive_transcription_review_status"] != "independently_reviewed_held":
        reasons.add("NO_HELD_TRANSCRIPTION")
    maps = {
        "date_status": {"printed_date_conflict":"DATE_CONFLICT", "unverified":"DATE_UNVERIFIED"},
        "geometry_status": {"unsupported_layout":"GEOMETRY_UNSUPPORTED", "ambiguous":"GEOMETRY_AMBIGUOUS", "unverified":"GEOMETRY_PENDING"},
        "method_status": {"incompatible":"METHOD_INCOMPATIBLE", "unverified":"METHOD_UNVERIFIED"},
        "scope_status": {"mixed_supermarkets":"SCOPE_INCOMPATIBLE", "typo_unresolved":"SCOPE_TYPO", "incompatible":"SCOPE_INCOMPATIBLE", "unverified":"SCOPE_INCOMPATIBLE"},
        "unit_status": {"unestablished":"UNIT_UNESTABLISHED", "incompatible":"UNIT_INCOMPATIBLE", "unverified":"UNIT_UNESTABLISHED"},
        "roster_status": {"unknown":"ROSTER_UNKNOWN", "ambiguous":"ROSTER_AMBIGUOUS"},
    }
    for key, choices in maps.items():
        if row[key] in choices:
            reasons.add(choices[row[key]])
    return reasons


def make_ledger(inventory, refs, rows, superseded):
    grouped = collections.defaultdict(list)
    report_versions = collections.defaultdict(set)
    for ref in refs.values():
        report_versions[ref["report_date"]].add(ref["pdf_sha256"])
    for row in rows.values():
        grouped[(row["report_date"], row["series_id"])].append(row)
    ledger = []
    listing_reason = {"absent":"LISTING_ABSENT", "unlinked_date":"LISTING_UNLINKED",
        "held_revision":"REVISED_LINK_HELD", "held_suffix":"SUFFIX_LINK_HELD",
        "held_label_typo_or_range":"TYPO_LINK_HELD"}
    for date in CALENDAR:
        listing = inventory[date]
        for series in SERIES:
            evidence = sorted(grouped[(date, series)], key=lambda row: row["row_id"])
            active = [row for row in evidence if row["row_id"] not in superseded]
            source_refs = sorted({row["receipt_ref_id"] for row in evidence})
            hashes = sorted({row["pdf_sha256"] for row in evidence})
            reasons = {"VERSION_AUTHORITY_UNKNOWN", "PIT_UNVERIFIED", "EXTERNAL_ADMISSION_REQUIRED"}
            if listing["discovery_state"] in listing_reason:
                reasons.add(listing_reason[listing["discovery_state"]])
            stage = "listing_only"
            physical = False
            conflict = len(report_versions[date]) > 1
            candidate = None
            if not active:
                if report_versions[date]:
                    reasons.add("PRIOR_CAPTURE_METADATA_MISSING")
                elif listing["discovery_state"] == "plain_link":
                    reasons.add("PRIOR_CAPTURE_METADATA_MISSING" if listing["fixture_capture_status"] == "fixture_preobserved_held" else "NOT_CAPTURED")
                if conflict:
                    reasons.add("VERSION_CONFLICT")
                    stage = "unresolved_version_conflict"
            else:
                # Ignore only immutable provenance identity and explicit addendum
                # reference in comparing equivalent active same-version diagnostics.
                fingerprints = set()
                for row in active:
                    ref = refs[row["receipt_ref_id"]]
                    semantic = {k: v for k, v in row.items() if k not in ("row_id","receipt_ref_id","supersedes_diagnostic_ref")}
                    semantic["review_state"] = ref["independent_review_state"]
                    semantic["capture_only"] = ref["geometry_receipt_sha256"] is None
                    fingerprints.add(obj_digest(semantic))
                    reasons.update(empirical_reasons(row, ref))
                conflict = conflict or len(hashes) > 1 or len(fingerprints) > 1
                if conflict:
                    reasons.add("VERSION_CONFLICT")
                    stage = "unresolved_version_conflict"
                else:
                    candidate = active[0]
                    ref = refs[candidate["receipt_ref_id"]]
                    pos = candidate["positive_transcription_review_status"]
                    if ref["geometry_receipt_sha256"] is None:
                        stage = "captured_held"
                    elif pos == "no_value":
                        stage = "geometry_no_value"
                    elif pos == "independently_reviewed_held":
                        stage = "reviewed_held_candidate"
                    else:
                        stage = "geometry_held_unreviewed"
                    physical = (stage == "reviewed_held_candidate" and
                        listing["discovery_state"] == "plain_link" and not (reasons - PHYSICAL_NONBLOCKING))
            verdict = None if candidate is None else {
                "date_status": candidate["date_status"], "geometry_status": candidate["geometry_status"],
                "method_status": candidate["method_status"], "scope_status": candidate["scope_status"],
                "unit_status": candidate["unit_status"], "roster_status": candidate["roster_status"],
                "market_roster_count": candidate["market_roster_count"],
                "positive_transcription_review_status": candidate["positive_transcription_review_status"],
                "revision_notice_status": candidate["revision_notice_status"],
                "prior_version_delta": candidate["prior_version_delta"],
                "capture_clock_consistent": candidate["capture_clock_consistent"],
            }
            ledger.append({
                "date":date, "series_id":series, "listing_state":listing["discovery_state"],
                "listing_url":listing["fixture_href"], "stage":stage,
                "version_hashes":hashes, "report_version_hashes":sorted(report_versions[date]), "receipt_ref_ids":source_refs,
                "all_diagnostic_row_ids":[row["row_id"] for row in evidence],
                "active_diagnostic_row_ids":[row["row_id"] for row in active],
                "diagnostic_verdict":verdict, "version_conflict":conflict,
                "physical_held_candidate":physical, "listing_plain_upper_bound":listing["discovery_state"] == "plain_link",
                "listing_plain_minus_known_unit_hold":listing["discovery_state"] == "plain_link" and date != KNOWN_UNIT_HOLD_DATE,
                "admission_state":"unadmitted", "actual_source_admitted":False, "model_ready":False,
                "feature_ready_at":None, "issue_eligible":False, "historical_point_in_time_verified":False,
                "published_time_verified":False, "authoritative_current_version_verified":False,
                "blocker_codes":sorted(reasons),
                "suggested_actions":sorted({ACTION.get(reason,"hold_and_review_metadata") for reason in reasons}),
            })
    return ledger


def validate_split(split, as_of, semantic_input_sha):
    if split is None:
        return None
    exact_keys(split, SPLIT_KEYS, "SPLIT_SCHEMA")
    req(split["schema"] == "foodcast.dpi.archive_split_fixture.v1" and split["cohort_ids"] == list(SERIES) and
        split["immutable_input_manifest_sha256"] == semantic_input_sha, "SPLIT_BINDING")
    req(stamp(split["precommitted_at_utc"], "+00:00") <= as_of, "SPLIT_PRECOMMIT_TIME")
    thresholds = {"minimum_history_calendar_days":365, "minimum_train_origins":180,
                  "minimum_validation_origins":30, "minimum_test_origins":30,
                  "minimum_gap_calendar_days":7, "prior_days":14, "future_days":7}
    req(all(type(split[k]) is int and split[k] == v for k,v in thresholds.items()), "SPLIT_THRESHOLDS")
    ranges = []
    for name in ("training","validation","test"):
        start = split[f"{name}_origin_start"]; end = split[f"{name}_origin_end"]
        req(type(start) is str and start in ORIGINS and type(end) is str and end in ORIGINS and start <= end, "SPLIT_RANGE")
        ranges.append((name, start, end))
    for a,b in zip(ranges, ranges[1:]):
        req((day(b[1])-day(a[2])).days >= 8, "SPLIT_GAP")
    return ranges


def window_days(origin):
    t = day(origin)
    return ([ (t+dt.timedelta(days=i)).isoformat() for i in range(-14,0)],
            [ (t+dt.timedelta(days=i)).isoformat() for i in range(1,8)])


def make_windows(ledger, ranges):
    daily = {(row["date"],row["series_id"]):row for row in ledger}
    windows = []
    for origin in ORIGINS:
        prior, targets = window_days(origin)
        assigned = next((name for name,start,end in ranges or [] if start <= origin <= end), "unassigned")
        for series in SERIES:
            def missing(dates, key):
                return [d for d in dates if not daily[(d,series)][key]]
            lp, lt = missing(prior,"listing_plain_upper_bound"), missing(targets,"listing_plain_upper_bound")
            up, ut = missing(prior,"listing_plain_minus_known_unit_hold"), missing(targets,"listing_plain_minus_known_unit_hold")
            hp, ht = missing(prior,"physical_held_candidate"), missing(targets,"physical_held_candidate")
            windows.append({
                "origin":origin, "series_id":series, "partition":assigned, "prior_dates":prior, "target_dates":targets,
                "listing_missing_prior":lp, "listing_missing_target":lt, "listing_complete":not(lp or lt),
                "listing_minus_known_unit_missing_prior":up, "listing_minus_known_unit_missing_target":ut,
                "listing_minus_known_unit_complete":not(up or ut),
                "held_missing_prior":hp, "held_missing_target":ht, "held_physical_complete":not(hp or ht),
                "held_blockers_prior":[{"date":d,"codes":daily[(d,series)]["blocker_codes"]} for d in hp],
                "held_blockers_target":[{"date":d,"codes":daily[(d,series)]["blocker_codes"]} for d in ht],
                "admitted_missing_prior":prior, "admitted_missing_target":targets, "admitted_complete":False,
                "pit_missing_prior":prior, "pit_missing_target":targets, "pit_complete":False,
                "model_ready":False, "issue_eligible":False,
            })
    return windows


def summarize(ledger, windows, ranges):
    result = {}
    for series in SERIES:
        items = [r for r in ledger if r["series_id"] == series]
        ws = [w for w in windows if w["series_id"] == series]
        physical_dates = [r["date"] for r in items if r["physical_held_candidate"]]
        result[series] = {
            "scheduled_dates":len(items), "listing_counts":dict(collections.Counter(r["listing_state"] for r in items)),
            "stage_counts":dict(collections.Counter(r["stage"] for r in items)),
            "captured_dates":sum(bool(r["version_hashes"]) for r in items),
            "reviewed_held_candidate_dates":sum(r["stage"] == "reviewed_held_candidate" for r in items),
            "physical_held_candidate_dates":len(physical_dates),
            "held_no_value_dates":sum(r["stage"] == "geometry_no_value" for r in items),
            "version_conflict_dates":sum(r["version_conflict"] for r in items),
            "admitted_dates":0,"pit_ready_dates":0,"scheduled_origins":len(ws),
            "listing_complete_origins":sum(w["listing_complete"] for w in ws),
            "listing_minus_known_unit_complete_origins":sum(w["listing_minus_known_unit_complete"] for w in ws),
            "held_complete_origins":sum(w["held_physical_complete"] for w in ws),
            "admitted_complete_origins":0,"pit_complete_origins":0,
            "held_physical_calendar_span": (day(physical_dates[-1])-day(physical_dates[0])).days+1 if physical_dates else 0,
            "admitted_history_calendar_days":0,
            "partition_counts": {name: {
                "scheduled":sum(w["partition"] == name for w in ws),
                "listing_complete":sum(w["partition"] == name and w["listing_complete"] for w in ws),
                "held_complete":sum(w["partition"] == name and w["held_physical_complete"] for w in ws),
                "admitted_complete":0,"pit_complete":0,
            } for name in ("training","validation","test","unassigned")},
        }
    aligned = collections.defaultdict(list)
    for w in windows:
        aligned[w["origin"]].append(w)
    intersections = {k:sum(len(group)==3 and all(w[k] for w in group) for group in aligned.values())
                     for k in ("listing_complete","listing_minus_known_unit_complete","held_physical_complete","admitted_complete","pit_complete")}
    groups = collections.defaultdict(list)
    for row in ledger:
        for reason in row["blocker_codes"]:
            groups[reason].append({"date":row["date"],"series_id":row["series_id"]})
    actions = [{"reason":code,"action":ACTION.get(code,"hold_and_review_metadata"),"count":len(groups[code]),"slots":groups[code]} for code in sorted(groups)]
    req(all(v["listing_complete_origins"]==235 and v["listing_minus_known_unit_complete_origins"]==216 for v in result.values()), "FIXTURE_ORACLE_MISMATCH")
    return {"per_series":result,"aligned_origin_intersections":intersections,"excluded_by_reason":actions,
            "scheduled_date_rows":len(ledger),"scheduled_origin_rows":len(windows),
            "split_status":"NOT_PRECOMMITTED" if ranges is None else "HOLD_NO_ADMITTED_HISTORY_OR_WINDOWS",
            "training_readiness":"HOLD", "actual_source_admitted":False,"training_executed":False}


def build_readiness(index_bytes, expected_index_sha256, projection_bytes, expected_projection_sha256, split=None):
    inventory = parse_inventory(index_bytes, expected_index_sha256)
    projection = parse_bytes(projection_bytes, expected_projection_sha256, MAX_PROJECTION_BYTES)
    canonical, refs, rows, superseded, as_of = validate_projection(projection, inventory)
    semantic_input_sha = obj_digest(canonical)
    ranges = validate_split(split, as_of, semantic_input_sha)
    ledger = make_ledger(inventory, refs, rows, superseded)
    windows = make_windows(ledger, ranges)
    req(len(ledger)==1998 and len(windows)==1935, "OUTPUT_DENOMINATOR")
    semantic = {"schema":"foodcast.dpi.fixture_archive_readiness.v1", "fixture_only":True,
                "actual_projection_enabled":False, "namespace":NAMESPACE,"series_ids":list(SERIES),
                "calendar_start":CALENDAR[0],"calendar_end":CALENDAR[-1],
                "origin_start":ORIGINS[0],"origin_end":ORIGINS[-1],
                "as_of_utc":canonical["as_of_utc"],"as_of_manila":canonical["as_of_manila"],
                "semantic_input_sha256":semantic_input_sha, "split":split,
                "receipt_refs":canonical["receipt_refs"],"evidence_rows":canonical["evidence_rows"],
                "superseded_diagnostic_rows":dict(sorted(superseded.items())),
                "ledger":ledger,"windows":windows, "summary":summarize(ledger,windows,ranges),
                "actual_source_admitted":False,"feature_ready_at":None,"model_ready":False,
                "historical_point_in_time_verified":False,"published_time_verified":False,"issue_eligible":False,
                "training_executed":False,"model_executed":False,"forecast_issued":False,
                "db_changed":False,"network_requests":0,"historic_average_changed":False}
    return {"semantic":semantic,"provenance":{"index_raw_sha256":expected_index_sha256,
            "projection_raw_sha256":expected_projection_sha256,"semantic_sha256":obj_digest(semantic)}}
