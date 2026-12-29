"""FOODCAST private fictional receipt adapter, bounded Stage 1B source views.

Retains Stage 1A JCS, independent mock authority and role-separated envelope
preflight, and price-free preissue knowledge. Stage 1B resolves the current
report graph, cell evidence and role admission and returns fictional exact
source views only. Actual-I certificate, issuance, terminal label K/frozen
grid/scorer, model execution and production path remain unimplemented.
All successful results are fictional and in-memory.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
import re

PROTOCOL_DESIGN_SHA = "bbbdf277aa6794f5151f185aff475d4e6ff18a02f16b5b8f099593fc171ff76e"
SCHEMA_CATALOG_SHA = "4254664f70098b97b1f5062484e00638c9f982aa00bc53a74fd294fc77578cf7"
# Exact approved R1.2 retained v1.1 catalog bytes are appended below by packaging.
# Cross_constraints are prose specifications; shape validation is intentionally
# not a substitute for the yet-held report resolution and model gates.
_CATALOG_BYTES = b'{\n  "schema": "FX-RECEIPT-ADAPTER-FIXTURE-CATALOG-1.1",\n  "status": "DESIGN_ONLY_NARROW_CORRECTION_NOT_IMPLEMENTED",\n  "domain": "Synthetic restricted JCS projection, not production protocol wire",\n  "limits": {\n    "input_utf8_bytes": 4194304,\n    "depth": 32,\n    "nodes": 65536,\n    "max_event_count": 4096,\n    "max_object_count": 512,\n    "max_grid_keys": 128,\n    "max_raw_object_bytes": 256,\n    "max_string_utf8_bytes": 256,\n    "calendar_ticks_per_day": 50,\n    "actual_UTC_dates_permitted": false\n  },\n  "notation": {\n    "all_objects": "Exact closed keys, all required; no defaults.",\n    "T": "Primitive, enum or record reference",\n    "question": "?T means JSON null or T",\n    "equal": "=true/=false/=null or decimal integer literal exact typed JSON scalar; other =TOKEN exact string",\n    "array": "[T;min;max;order] strict bounded array; SELF ascending unique primitive; property names/composite orders in companion; no duplicate IDs",\n    "tagged": "TaggedPayload is exact event_tagged_union dispatch by header.event_type",\n    "source": "No actual runtime code; cross-field rules normative in companion"\n  },\n  "primitives": {\n    "FxId": {\n      "type": "string",\n      "regex": "^FX-[A-Z0-9][A-Z0-9_-]{0,62}$"\n    },\n    "Hash": {\n      "type": "string",\n      "regex": "^[0-9a-f]{64}$"\n    },\n    "Tick": {\n      "type": "integer",\n      "min": 0,\n      "max": 1000000\n    },\n    "Day": {\n      "type": "integer",\n      "min": 0,\n      "max": 19999\n    },\n    "Seq": {\n      "type": "integer",\n      "min": 1,\n      "max": 4096\n    },\n    "Count": {\n      "type": "integer",\n      "min": 0,\n      "max": 65536\n    },\n    "ByteCount": {\n      "type": "integer",\n      "min": 1,\n      "max": 1048576\n    },\n    "SafeInt": {\n      "type": "integer",\n      "min": -9007199254740991,\n      "max": 9007199254740991\n    },\n    "Lead": {\n      "type": "integer",\n      "min": 0,\n      "max": 30\n    },\n    "Decimal": {\n      "type": "string",\n      "regex": "^(?:0|[1-9][0-9]{0,5})(?:\\\\.[0-9]{0,5}[1-9])?$",\n      "rule": "positive >0, lexical 0 invalid; no floats/coercion or redundant fractional zero"\n    },\n    "FxText": {\n      "type": "string",\n      "regex": "^FX-[A-Z0-9][A-Z0-9 _.-]{0,91}$"\n    },\n    "FxBytes": {\n      "type": "string",\n      "regex": "^FX-[A-Z0-9][A-Z0-9 _.:/-]{0,249}$",\n      "rule": "exact ASCII bytes, no real file/URL data"\n    },\n    "Bool": {\n      "type": "boolean"\n    },\n    "TransportBytes": {\n      "type": "integer",\n      "min": 1,\n      "max": 4194304\n    }\n  },\n  "enums": {\n    "Namespace": [\n      "FX_ONLY"\n    ],\n    "WireRole": [\n      "NONE",\n      "FEATURE",\n      "TARGET_LABEL"\n    ],\n    "ViewPurpose": [\n      "FEATURE",\n      "FIT_LABEL",\n      "OUTCOME_LABEL"\n    ],\n    "ActorRole": [\n      "COLLECTOR",\n      "META_A",\n      "META_B",\n      "CELL_A",\n      "CELL_B",\n      "MATCHER",\n      "PROOF_A",\n      "PROOF_B",\n      "RESOLVER",\n      "ADMITTER",\n      "CLOCK_VERIFIER",\n      "PREFIX_VERIFIER",\n      "KNOWLEDGE_VERIFIER",\n      "MODEL_FIXTURE_ATTESTOR",\n      "ISSUE_VERIFIER",\n      "TERMINAL_VERIFIER",\n      "OWNER_FIXTURE"\n    ],\n    "SourceKind": [\n      "REPORT",\n      "PROOF",\n      "MODEL_FIXTURE",\n      "OUTPUT_FIXTURE"\n    ],\n    "ReportKind": [\n      "FX_DPI"\n    ],\n    "Method": [\n      "FX_PREVAILING_MEAN"\n    ],\n    "Currency": [\n      "FX_CURRENCY"\n    ],\n    "Unit": [\n      "FX_KG"\n    ],\n    "ReviewSlot": [\n      "A",\n      "B"\n    ],\n    "ReviewResult": [\n      "ACCEPT",\n      "HELD"\n    ],\n    "MatchResult": [\n      "MATCHED_HELD_NOT_ADMITTED",\n      "DISAGREEMENT_HELD"\n    ],\n    "TokenKind": [\n      "NUMERIC_EXACT",\n      "EXPLICIT_NOT_AVAILABLE",\n      "NOT_LISTED",\n      "ILLEGIBLE",\n      "CONFLICT",\n      "OTHER_HELD"\n    ],\n    "CandidateNature": [\n      "INITIAL",\n      "PLAUSIBLE_COMPETING",\n      "SAME_BYTES_ALIAS"\n    ],\n    "AttemptResult": [\n      "COMPLETE_SUCCESS",\n      "NOT_LISTED",\n      "NOT_AVAILABLE",\n      "TRANSPORT_FAILURE",\n      "HTTP_NON_SUCCESS",\n      "INCOMPLETE",\n      "UNSAFE_REDIRECT",\n      "TOO_LARGE",\n      "FORMAT_UNVERIFIED",\n      "CLOCK_UNVERIFIED"\n    ],\n    "RelationKind": [\n      "AUTHORITY_CONFIRMED_SUPERSEDES",\n      "REVIEWED_EQUIVALENT",\n      "RESOLVED_NOT_SAME_LOGICAL_KEY"\n    ],\n    "ResolutionResult": [\n      "ACCEPTED",\n      "HELD"\n    ],\n    "AdmissionDecision": [\n      "ADMITTED_FEATURE",\n      "ADMITTED_TARGET_LABEL",\n      "HELD"\n    ],\n    "HorizonKind": [\n      "FX_DAILY",\n      "FX_WEEKLY_D1_D7",\n      "FX_MONTHLY_D1_D30",\n      "FX_MONTHLY_D0_D29"\n    ],\n    "ObjectAccess": [\n      "METADATA",\n      "FEATURE_ONLY",\n      "FIT_LABEL_ONLY",\n      "OUTCOME_LABEL_ONLY",\n      "FIXTURE_MODEL_ONLY"\n    ],\n    "ProjectionMode": [\n      "OPEN",\n      "OPAQUE"\n    ],\n    "KnowledgeChannel": [\n      "INPUT_DISCOVERY",\n      "OUTCOME_METADATA"\n    ],\n    "WitnessKind": [\n      "RELEASED",\n      "OBSERVED",\n      "KNOWN",\n      "PLAUSIBLE_UNRESOLVED"\n    ],\n    "KnowledgeDecision": [\n      "CLEAR_BOUNDED",\n      "KNOWN_TARGET_HELD",\n      "ISSUE_TIME_UNCERTAIN"\n    ],\n    "ForecastStatus": [\n      "FORECAST_ISSUED",\n      "INPUT_HELD",\n      "MODEL_NOT_READY",\n      "RUNTIME_HELD",\n      "MISSED_ORIGIN",\n      "KNOWN_TARGET_HELD",\n      "ISSUE_TIME_UNCERTAIN",\n      "OTHER_HELD"\n    ],\n    "LabelStatus": [\n      "LABEL_ELIGIBLE",\n      "LABEL_MISSING",\n      "LABEL_LATE",\n      "LABEL_CONFLICT",\n      "LABEL_NOT_ADMITTED",\n      "LABEL_WRONG_IDENTITY_OR_STATISTIC",\n      "LABEL_KNOWN_TARGET_HELD",\n      "LABEL_OTHER_HELD"\n    ],\n    "HoldReason": [\n      "MISSING",\n      "LATE",\n      "CONFLICT",\n      "UNRESOLVED_CANDIDATE",\n      "IDENTITY_STATISTIC",\n      "NO_ADMISSION",\n      "UNVERIFIED_CLOCK",\n      "INCOMPLETE_CLOSURE",\n      "INVALID_ISSUE",\n      "MODEL_GATE",\n      "RUNTIME_GATE",\n      "MISSED",\n      "KNOWN_TARGET",\n      "OTHER_CONTROLLED"\n    ],\n    "ResolverStatus": [\n      "OBSERVED_ELIGIBLE",\n      "NO_OBSERVATION_IN_COMPLETE_SCOPE",\n      "LATE_OR_NOT_ADMITTED",\n      "HELD_CONFLICT",\n      "HELD_SOURCE_OR_IDENTITY",\n      "HELD_UNKNOWN_COVERAGE"\n    ],\n    "StructuralReason": [\n      "INVALID_JSON",\n      "SCHEMA_MISMATCH",\n      "AUTHORITY_MISMATCH",\n      "ROLE_ACCESS_DENIED",\n      "HASH_MISMATCH",\n      "ALLOWLIST_MISMATCH",\n      "CHRONOLOGY_INVALID",\n      "DEPENDENCY_INVALID",\n      "PREFIX_INCOMPLETE",\n      "GRID_INTEGRITY_HOLD",\n      "SCHEMA_UNSUPPORTED",\n      "RESOURCE_LIMIT"\n    ],\n    "ScoreDisposition": [\n      "DIAGNOSTIC_GRID_INTEGRITY_HOLD",\n      "NOT_SCORABLE_NO_ELIGIBLE_INTERSECTION",\n      "FICTIONAL_CONDITIONAL_INTERSECTION_ONLY"\n    ],\n    "TargetEvidence": [\n      "NONE",\n      "EXACT_TRUSTED",\n      "UNRESOLVED_POSSIBLE",\n      "BOUNDED_POSSIBLE"\n    ],\n    "ViewValueKind": [\n      "OBSERVED",\n      "UNAVAILABLE"\n    ],\n    "EventTag": [\n      "REPORT_DISCOVERY",\n      "CAPTURE_ATTEMPT",\n      "SNAPSHOT_HELD",\n      "REPORT_META_REVIEW",\n      "REPORT_META_MATCH",\n      "FEATURE_CELL_REVIEW",\n      "FEATURE_CELL_MATCH",\n      "FIT_CELL_REVIEW",\n      "FIT_CELL_MATCH",\n      "OUTCOME_CELL_REVIEW",\n      "OUTCOME_CELL_MATCH",\n      "REPORT_PROOF_REVIEW",\n      "REPORT_RESOLUTION",\n      "FEATURE_ADMISSION",\n      "FIT_LABEL_ADMISSION",\n      "OUTCOME_LABEL_ADMISSION"\n    ],\n    "IssueStage": [\n      "FEATURE_VIEW",\n      "FIT_VIEW",\n      "MODEL",\n      "OUTPUT",\n      "KNOWLEDGE",\n      "ISSUE_START",\n      "ISSUE_OCCURRENCE",\n      "ISSUE_COMPLETE",\n      "TERMINAL_SEAL",\n      "ACTUAL_K_CERTIFICATE"\n    ],\n    "GraphStatus": [\n      "REPORT_RESOLVED",\n      "REPORT_EMPTY",\n      "REPORT_HELD_CONFLICT",\n      "REPORT_HELD_SCOPE",\n      "REPORT_HELD_UNKNOWN"\n    ]\n  },\n  "records": {\n    "Interval": {\n      "closed": true,\n      "required_fields": {\n        "lo": "Tick",\n        "nominal": "Tick",\n        "hi": "Tick"\n      },\n      "cross_constraints": "lo<=nominal<=hi; uncertainty <= policy max width; symbolic only"\n    },\n    "EventTimes": {\n      "closed": true,\n      "required_fields": {\n        "start": "Interval",\n        "complete": "Interval",\n        "seal": "Interval",\n        "anchor_observed": "Interval"\n      },\n      "cross_constraints": "start/completion/seal/anchor chronological rule in companion"\n    },\n    "ActorGrant": {\n      "closed": true,\n      "required_fields": {\n        "actor_id": "FxId",\n        "actor_role": "ActorRole"\n      },\n      "cross_constraints": ""\n    },\n    "FixtureAuthority": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-AUTHORITY-1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "protocol_design_sha": "Hash",\n        "schema_catalog_sha": "Hash",\n        "registry_sha": "Hash",\n        "grid_sha": "Hash",\n        "policy_sha": "Hash",\n        "clock_id": "FxId",\n        "trust_provider_id": "FxId",\n        "actor_grants": "[ActorGrant;1;64;actor_id]",\n        "precommit_sha": "Hash"\n      },\n      "cross_constraints": "Out-of-bundle pin; distinct actor IDs, exact grants protocol_design_sha and schema_catalog_sha expected exact artifact pins; trust root digest external; precommit separate canonical hash."\n    },\n    "FixturePolicy": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-POLICY-1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "ticks_per_day": "=50",\n        "clock_max_width": "Count",\n        "strict_source_upper_before_cutoff": "=true",\n        "fill_enabled": "=false",\n        "allow_model_execution": "=false",\n        "allow_score_calculation": "=false",\n        "allow_production": "=false",\n        "allow_news": "=false",\n        "label_vintage_policy": "=LATEST_AUTHORITY_RESOLVED_AT_FX_CUTOFF",\n        "resolver_policy": "=UNIQUE_LINEAR_REPORT_GRAPH",\n        "equivalence_tie_policy": "=EARLIEST_TRUSTED_CAPTURE_THEN_HASH",\n        "knowledge_policy": "=CLOSED_BOTH_CHANNELS_NO_POSSIBLE_PRIOR",\n        "fixture_intersection_policy": "=COUNTS_ONLY",\n        "max_canonical_bytes": "ByteCount",\n        "max_events": "Seq",\n        "max_nodes": "Count",\n        "max_objects": "Count",\n        "max_expected_keys": "Count",\n        "max_report_candidates": "Count",\n        "max_json_depth": "Count"\n      },\n      "cross_constraints": "All policy limits >0 and <= catalog ceilings; clock_max_width<=5; never actual authority max_canonical_bytes<=1048576; source objects FxBytes are much narrower. ObjectBytes fixture strings <=253 ASCII bytes, declared object cap effective<=256; trust package/transport ceilings separate."\n    },\n    "RegistryEntry": {\n      "closed": true,\n      "required_fields": {\n        "series_id": "FxId",\n        "product_category": "FxText",\n        "product_name": "FxText",\n        "product_variant": "FxText",\n        "commodity_origin": "FxText",\n        "model_unit": "FxText",\n        "source_lineage": "FxId",\n        "report_family": "FxId",\n        "geography": "FxId",\n        "market_scope": "FxId",\n        "method": "Method",\n        "statistic_revision": "FxId",\n        "currency": "Currency",\n        "unit": "Unit",\n        "source_cell_definition": "FxId"\n      },\n      "cross_constraints": "Exact injective five-field model tuple; exact full semantic scope"\n    },\n    "Registry": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-REGISTRY-1",\n        "study_id": "FxId",\n        "entries": "[RegistryEntry;1;32;series_id]"\n      },\n      "cross_constraints": ""\n    },\n    "ReportKey": {\n      "closed": true,\n      "required_fields": {\n        "source_lineage": "FxId",\n        "report_family": "FxId",\n        "geography": "FxId",\n        "market_scope": "FxId",\n        "report_kind": "ReportKind",\n        "printed_day": "Day",\n        "edition_id": "?FxId"\n      },\n      "cross_constraints": ""\n    },\n    "ReportScope": {\n      "closed": true,\n      "required_fields": {\n        "report_key_id": "Hash",\n        "key": "ReportKey",\n        "expected_series_ids": "[FxId;1;32;SELF]"\n      },\n      "cross_constraints": "report_key_id hash canonical ReportKey; complete expected scope from registry+grid"\n    },\n    "CellIdentity": {\n      "closed": true,\n      "required_fields": {\n        "report_key_id": "Hash",\n        "series_id": "FxId",\n        "printed_day": "Day"\n      },\n      "cross_constraints": "cell_id hash canonical CellIdentity; exact day/series/report join"\n    },\n    "OriginSpec": {\n      "closed": true,\n      "required_fields": {\n        "origin_id": "FxId",\n        "origin_day": "Day",\n        "history_start_day": "Day",\n        "F": "?Tick",\n        "O": "Tick",\n        "D": "Tick",\n        "expected_key_ids": "[Hash;1;128;SELF]"\n      },\n      "cross_constraints": "history start<=origin day; F<=O when present; O in exact symbolic origin interval; D>=O"\n    },\n    "Window": {\n      "closed": true,\n      "required_fields": {\n        "days": "[Day;1;30;CONSECUTIVE]",\n        "onset": "Tick",\n        "end_exclusive": "Tick"\n      },\n      "cross_constraints": "onset=50*first day; end=50*(last+1)"\n    },\n    "ForecastKey": {\n      "closed": true,\n      "required_fields": {\n        "study_id": "FxId",\n        "origin_id": "FxId",\n        "series_id": "FxId",\n        "horizon": "HorizonKind",\n        "lead": "Lead",\n        "window": "Window"\n      },\n      "cross_constraints": ""\n    },\n    "KeyEntry": {\n      "closed": true,\n      "required_fields": {\n        "key_id": "Hash",\n        "key": "ForecastKey",\n        "label_cutoff_L": "Tick",\n        "label_vintage_policy": "=LATEST_AUTHORITY_RESOLVED_AT_FX_CUTOFF",\n        "label_scope_id": "FxId"\n      },\n      "cross_constraints": "key_id=hash(key); L>end_exclusive"\n    },\n    "FixtureGrid": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-GRID-1",\n        "study_id": "FxId",\n        "origins": "[OriginSpec;1;32;origin_id]",\n        "keys": "[KeyEntry;1;128;key_id]",\n        "report_scopes": "[ReportScope;1;512;report_key_id]",\n        "expected_key_count": "Count"\n      },\n      "cross_constraints": "Tiny FX scopes only; exact slices and report keys for all history/target days; no real grid Include exact approved FitScope report/day/series in report_scopes, not inferred from rows."\n    },\n    "ObjectPermit": {\n      "closed": true,\n      "required_fields": {\n        "object_id": "FxId",\n        "kind": "SourceKind",\n        "access": "ObjectAccess",\n        "content_sha": "Hash",\n        "length_bytes": "ByteCount",\n        "scope_report_key_id": "?Hash",\n        "scope_series_id": "?FxId",\n        "scope_day": "?Day"\n      },\n      "cross_constraints": "Trusted separate exact scoped synthetic object permit; no broad object store"\n    },\n    "ObjectBytes": {\n      "closed": true,\n      "required_fields": {\n        "object_id": "FxId",\n        "bytes_ascii": "FxBytes"\n      },\n      "cross_constraints": "exact ASCII bytes, length+SHA verified"\n    },\n    "DependencyRef": {\n      "closed": true,\n      "required_fields": {\n        "event_id": "Hash",\n        "event_type": "EventTag",\n        "payload_sha": "Hash",\n        "wire_role": "WireRole"\n      },\n      "cross_constraints": ""\n    },\n    "EventHeader": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-EVENT-1",\n        "study_id": "FxId",\n        "protocol_sha": "Hash",\n        "precommit_sha": "Hash",\n        "event_seq": "Seq",\n        "previous_event_id": "?Hash",\n        "event_type": "EventTag",\n        "wire_role": "WireRole",\n        "dependency_refs": "[DependencyRef;0;256;event_id]",\n        "times": "EventTimes",\n        "clock_evidence_id": "FxId",\n        "actor_id": "FxId",\n        "actor_role": "ActorRole",\n        "actor_attestation_id": "FxId"\n      },\n      "cross_constraints": "Fixture authority projection; exact dependency IDs/types/role/payload hashes; prior contiguous seq"\n    },\n    "EventEnvelope": {\n      "closed": true,\n      "required_fields": {\n        "header": "EventHeader",\n        "payload": "TaggedPayload",\n        "event_id": "Hash"\n      },\n      "cross_constraints": "event_id=SHA256(JCS({header,payload})); fixture-only projection, not actual protocol wire"\n    },\n    "IndexEntry": {\n      "closed": true,\n      "required_fields": {\n        "header": "EventHeader",\n        "event_id": "Hash",\n        "payload_sha": "Hash",\n        "projection": "ProjectionMode"\n      },\n      "cross_constraints": "Price-free control projection, no payload; OPEN verifies full envelope, OPAQUE trusted independent projection only"\n    },\n    "PrefixIndex": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-PREFIX-INDEX-1",\n        "study_id": "FxId",\n        "purpose": "ViewPurpose",\n        "phase_id": "FxId",\n        "cutoff_C": "Tick",\n        "terminal_seq": "Count",\n        "terminal_event_id": "?Hash",\n        "entries": "[IndexEntry;0;4096;event_seq_CONTIGUOUS]"\n      },\n      "cross_constraints": "Complete contiguous index and valid closure; contributing event+anchor upper<C"\n    },\n    "ActorAttestation": {\n      "closed": true,\n      "required_fields": {\n        "attestation_id": "FxId",\n        "event_id": "Hash",\n        "actor_id": "FxId",\n        "actor_role": "ActorRole",\n        "verified": "=true"\n      },\n      "cross_constraints": "Trusted independent fixture proof only"\n    },\n    "ClockAttestation": {\n      "closed": true,\n      "required_fields": {\n        "clock_evidence_id": "FxId",\n        "event_id": "Hash",\n        "clock_id": "FxId",\n        "times": "EventTimes",\n        "verified": "=true"\n      },\n      "cross_constraints": "Trusted exact mock clock/time fields"\n    },\n    "OrderProof": {\n      "closed": true,\n      "required_fields": {\n        "predecessor_event_id": "Hash",\n        "successor_event_id": "Hash",\n        "same_tick": "Tick",\n        "verified": "=true"\n      },\n      "cross_constraints": "Only exact equality ordering proof; no cutoff relaxation"\n    },\n    "CandidateSet": {\n      "closed": true,\n      "required_fields": {\n        "report_key_id": "Hash",\n        "candidate_ids": "[FxId;0;64;SELF]"\n      },\n      "cross_constraints": "All scoped candidates including failed/no digest/excluded; cannot omit"\n    },\n    "PrefixClosure": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-PREFIX-CLOSURE-1",\n        "closure_id": "FxId",\n        "study_id": "FxId",\n        "purpose": "ViewPurpose",\n        "phase_id": "FxId",\n        "cutoff_C": "Tick",\n        "index_sha": "Hash",\n        "terminal_seq": "Count",\n        "terminal_event_id": "?Hash",\n        "candidate_sets": "[CandidateSet;0;512;report_key_id]",\n        "expected_report_key_ids": "[Hash;0;512;SELF]",\n        "opaque_event_ids": "[Hash;0;4096;SELF]",\n        "open_event_ids": "[Hash;0;4096;SELF]",\n        "collector_inventory_sha": "Hash",\n        "authority_sha": "Hash",\n        "boundary_evidence_id": "FxId",\n        "verifier_actor_id": "FxId",\n        "complete_verified": "=true",\n        "scope_id": "FxId"\n      },\n      "cross_constraints": "Externally pinned trusted closed prefix inventory; scope, complete membership, no retroactive receipt"\n    },\n    "PrefixTrustSlice": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-PREFIX-TRUST-1",\n        "authority_sha": "Hash",\n        "phase_id": "FxId",\n        "purpose": "ViewPurpose",\n        "cutoff_C": "Tick",\n        "index_sha": "Hash",\n        "closure": "PrefixClosure",\n        "object_permits": "[ObjectPermit;0;512;object_id]",\n        "actors": "[ActorAttestation;0;4096;event_id]",\n        "clocks": "[ClockAttestation;0;4096;event_id]",\n        "same_tick_orders": "[OrderProof;0;4096;predecessor_event_id+successor_event_id]",\n        "opaque_verified_event_ids": "[Hash;0;4096;SELF]",\n        "scope_id": "FxId",\n        "allowed_cell_ids": "[Hash;0;512;SELF]",\n        "object_readbacks": "[ObjectReadbackProof;0;512;capture_event_id]",\n        "target_end_proofs": "[TargetEndProof;0;512;cell_id]"\n      },\n      "cross_constraints": "Independent trusted slice expected digest separate from candidate; exact OPAQUE verification mock Target-end proof exactly one per allowed historical/target label cell, empty for FEATURE."\n    },\n    "FeaturePacket": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-FEATURE-PACKET-1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "phase_id": "FxId",\n        "origin_id": "FxId",\n        "index": "PrefixIndex",\n        "open_envelopes": "[EventEnvelope;0;4096;header.event_seq]",\n        "objects": "[ObjectBytes;0;512;object_id]"\n      },\n      "cross_constraints": "No FIT/OUTCOME payloads or label objects; exact permitted metadata/feature role"\n    },\n    "FitLabelPacket": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-FIT-LABEL-PACKET-1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "phase_id": "FxId",\n        "origin_id": "FxId",\n        "fit_scope_id": "FxId",\n        "index": "PrefixIndex",\n        "open_envelopes": "[EventEnvelope;0;4096;header.event_seq]",\n        "objects": "[ObjectBytes;0;512;object_id]"\n      },\n      "cross_constraints": "Only authorized separate training target-label scope; no outcome payloads"\n    },\n    "OutcomeLabelPacket": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-OUTCOME-LABEL-PACKET-1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "phase_id": "FxId",\n        "label_scope_id": "FxId",\n        "index": "PrefixIndex",\n        "open_envelopes": "[EventEnvelope;0;4096;header.event_seq]",\n        "objects": "[ObjectBytes;0;512;object_id]"\n      },\n      "cross_constraints": "Physically distinct later outcome role, never early handle"\n    },\n    "ObservationToken": {\n      "closed": true,\n      "required_fields": {\n        "token_kind": "TokenKind",\n        "value_decimal": "?Decimal",\n        "raw_lexeme": "?Decimal"\n      },\n      "cross_constraints": "NUMERIC_EXACT both positive equal under fixture canonical-only rule; other statuses both null"\n    },\n    "Locator": {\n      "closed": true,\n      "required_fields": {\n        "cell_id": "Hash",\n        "locator_id": "FxId",\n        "content_sha": "Hash"\n      },\n      "cross_constraints": "Exact synthetic semantic locator; no I/O"\n    },\n    "RelationAssertion": {\n      "closed": true,\n      "required_fields": {\n        "relation_id": "FxId",\n        "assertion_kind": "RelationKind",\n        "report_key_id": "Hash",\n        "left_candidate_id": "FxId",\n        "left_content_sha": "?Hash",\n        "right_candidate_id": "?FxId",\n        "right_content_sha": "?Hash",\n        "proof_object_id": "FxId",\n        "proof_sha": "Hash",\n        "scope_series_ids": "[FxId;0;32;SELF]",\n        "equivalence_pairs": "[EquivalencePair;0;32;cell_id]"\n      },\n      "cross_constraints": "Kind-specific exact direction/exclusion/equivalence scope"\n    },\n    "EquivalencePair": {\n      "closed": true,\n      "required_fields": {\n        "cell_id": "Hash",\n        "left_match_event_id": "Hash",\n        "right_match_event_id": "Hash"\n      },\n      "cross_constraints": "Whole required dependent set; authorized same-role exact match"\n    },\n    "DiscoveryPayload": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "report_key_id": "Hash",\n        "nature": "CandidateNature",\n        "known_content_sha": "?Hash",\n        "proof_object_id": "FxId"\n      },\n      "cross_constraints": "Independent of extracted cells; exact scoped proof"\n    },\n    "CapturePayload": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "report_key_id": "Hash",\n        "attempt_id": "FxId",\n        "result": "AttemptResult",\n        "object_id": "?FxId",\n        "content_sha": "?Hash",\n        "length_bytes": "?ByteCount",\n        "complete_observation": "?Interval"\n      },\n      "cross_constraints": "Success all nonnull and exact object/readback/time; failure null, no PDF"\n    },\n    "SnapshotPayload": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "report_key_id": "Hash",\n        "capture_event_id": "Hash",\n        "content_sha": "Hash",\n        "object_id": "FxId"\n      },\n      "cross_constraints": ""\n    },\n    "MetaReviewPayload": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "report_key_id": "Hash",\n        "snapshot_event_id": "Hash",\n        "content_sha": "Hash",\n        "slot": "ReviewSlot",\n        "printed_day": "Day",\n        "method": "Method",\n        "statistic_revision": "FxId",\n        "currency": "Currency",\n        "unit": "Unit",\n        "source_scope_sha": "Hash",\n        "roster_context_id": "FxId",\n        "verdict": "ReviewResult"\n      },\n      "cross_constraints": ""\n    },\n    "MetaMatchPayload": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "report_key_id": "Hash",\n        "content_sha": "Hash",\n        "review_A": "Hash",\n        "review_B": "Hash",\n        "verdict": "MatchResult"\n      },\n      "cross_constraints": ""\n    },\n    "CellReviewPayload": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "cell": "CellIdentity",\n        "content_sha": "Hash",\n        "meta_match_event_id": "Hash",\n        "purpose": "ViewPurpose",\n        "slot": "ReviewSlot",\n        "locator": "Locator",\n        "token": "ObservationToken",\n        "verdict": "ReviewResult"\n      },\n      "cross_constraints": "Separate role-specific tagged payload access"\n    },\n    "CellMatchPayload": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "cell": "CellIdentity",\n        "content_sha": "Hash",\n        "purpose": "ViewPurpose",\n        "review_A": "Hash",\n        "review_B": "Hash",\n        "verdict": "MatchResult"\n      },\n      "cross_constraints": "Derive token from two matched reviews; no copied number in header"\n    },\n    "ProofReviewPayload": {\n      "closed": true,\n      "required_fields": {\n        "assertion": "RelationAssertion",\n        "slot": "ReviewSlot",\n        "verdict": "ReviewResult"\n      },\n      "cross_constraints": ""\n    },\n    "ResolutionPayload": {\n      "closed": true,\n      "required_fields": {\n        "assertion": "RelationAssertion",\n        "proof_A": "Hash",\n        "proof_B": "Hash",\n        "decision": "ResolutionResult"\n      },\n      "cross_constraints": ""\n    },\n    "AdmissionPayload": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "cell": "CellIdentity",\n        "content_sha": "Hash",\n        "purpose": "ViewPurpose",\n        "match_event_id": "Hash",\n        "applicable_resolution_event_ids": "[Hash;0;128;SELF]",\n        "decision": "AdmissionDecision",\n        "authority_sha": "Hash"\n      },\n      "cross_constraints": ""\n    },\n    "FeatureRow": {\n      "closed": true,\n      "required_fields": {\n        "cell": "CellIdentity",\n        "status": "ResolverStatus",\n        "value_kind": "ViewValueKind",\n        "value_decimal": "?Decimal",\n        "observed_price_decimal": "?Decimal",\n        "is_observed": "Bool",\n        "source_sha": "?Hash",\n        "candidate_id": "?FxId",\n        "admission_id": "?Hash",\n        "report_resolution_sha": "Hash"\n      },\n      "cross_constraints": "Only eligible observed values nonnull; held null/false, no fill"\n    },\n    "KnowledgeWitness": {\n      "closed": true,\n      "required_fields": {\n        "witness_id": "FxId",\n        "channel": "KnowledgeChannel",\n        "series_id": "FxId",\n        "component_day": "Day",\n        "report_key_id": "Hash",\n        "candidate_id": "FxId",\n        "content_sha": "?Hash",\n        "kind": "WitnessKind",\n        "evidence": "TargetEvidence",\n        "availability": "?Interval",\n        "witness_event_id": "Hash",\n        "witness_proof_sha": "Hash"\n      },\n      "cross_constraints": "Exact WitnessCore fields plus witness_proof_sha. Construct core -> proof binding core digest -> proof digest -> full witness -> register; no hash cycle. EXACT_TRUSTED actual occurrence, BOUNDED_POSSIBLE independently verified metadata interval only, UNRESOLVED_POSSIBLE uncertain, NONE invalid in witness row. No numeric outcome."\n    },\n    "ComponentIdentity": {\n      "closed": true,\n      "required_fields": {\n        "series_id": "FxId",\n        "day": "Day",\n        "report_key_id": "Hash"\n      },\n      "cross_constraints": ""\n    },\n    "WitnessInventory": {\n      "closed": true,\n      "required_fields": {\n        "component": "ComponentIdentity",\n        "input_channel_witness_ids": "[FxId;0;128;SELF]",\n        "outcome_channel_witness_ids": "[FxId;0;128;SELF]"\n      },\n      "cross_constraints": "Both channels explicit, all candidates, held/superseded retained"\n    },\n    "KnowledgeRegister": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-KNOWLEDGE-REGISTER-1.1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "origin_id": "FxId",\n        "expected_key_ids": "[Hash;1;128;SELF]",\n        "witnesses": "[KnowledgeWitness;0;512;witness_id]",\n        "inventory": "[WitnessInventory;1;512;series_id_then_day_then_report_key_id]",\n        "planned_issuance_window": "Interval"\n      },\n      "cross_constraints": "Preissue price-free inventory closure for exact origin and conservative planned issuance window; not actual I/no-gap transcript. All full witnesses pin proofs of exact WitnessCore; both channels and exact component set."\n    },\n    "KnowledgeTrust": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-KNOWLEDGE-TRUST-1.1",\n        "authority_sha": "Hash",\n        "register_sha": "Hash",\n        "origin_id": "FxId",\n        "verifier_actor_id": "FxId",\n        "inventory_sha": "Hash",\n        "all_witness_ids": "[FxId;0;512;SELF]",\n        "witness_proof_shas": "[Hash;0;512;SELF]",\n        "gate_seal": "Interval",\n        "complete_verified": "=true",\n        "witness_proofs": "[KnowledgeWitnessProof;0;512;witness_id]",\n        "planned_issuance_window": "Interval",\n        "gate_anchor": "Interval",\n        "preissue_closure_evidence_id": "FxId"\n      },\n      "cross_constraints": "Independently pinned preissue register+inventory and complete proof through K gate, exact planned issuance window; evidence observation/seal/anchor sane, all evidence anchors before gate seal, gate seal upper<gate anchor lower, gate anchor before output freeze. No actual occurrence/no-gap transcript in early trust."\n    },\n    "KnowledgeKeyDecision": {\n      "closed": true,\n      "required_fields": {\n        "key_id": "Hash",\n        "decision": "KnowledgeDecision",\n        "reason": "?HoldReason",\n        "witness_ids": "[FxId;0;512;SELF]"\n      },\n      "cross_constraints": ""\n    },\n    "KnowledgeDecisionManifest": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-KNOWLEDGE-DECISIONS-1.1",\n        "study_id": "FxId",\n        "origin_id": "FxId",\n        "register_sha": "Hash",\n        "trust_slice_sha": "Hash",\n        "key_decisions": "[KnowledgeKeyDecision;1;128;key_id]",\n        "planned_issuance_window": "Interval",\n        "gate_seal": "Interval",\n        "gate_anchor": "Interval"\n      },\n      "cross_constraints": "Price-free PREISSUE stage only; exact register/trust/window/gate pins and per-key decisions. Freeze prior to output. No actual I or final certificate hash."\n    },\n    "IssueOccurrence": {\n      "closed": true,\n      "required_fields": {\n        "occurrence_id": "FxId",\n        "origin_id": "FxId",\n        "authority_sha": "Hash",\n        "grid_sha": "Hash",\n        "input_view_sha": "Hash",\n        "fit_view_sha": "?Hash",\n        "model_fixture_sha": "Hash",\n        "prediction_manifest_sha": "Hash",\n        "knowledge_decisions_sha": "Hash",\n        "source_view_seal": "Interval",\n        "model_seal": "Interval",\n        "output_seal": "Interval",\n        "issue_operation_start": "Interval",\n        "actual_issue": "Interval",\n        "terminal_seal": "Interval",\n        "source_view_anchor": "Interval",\n        "fit_view_seal": "?Interval",\n        "fit_view_anchor": "?Interval",\n        "model_anchor": "Interval",\n        "output_anchor": "Interval",\n        "issue_complete": "Interval",\n        "terminal_anchor": "Interval",\n        "knowledge_certificate_sha": "Hash"\n      },\n      "cross_constraints": "Synthetic only; frozen preissue decisions before output, exact actual-through-I certificate digest before terminal seal, protocol bounds. Actual issue bracket contained in preissue planned window; no output manifest/row references final certificate."\n    },\n    "OriginTerminalClosure": {\n      "closed": true,\n      "required_fields": {\n        "origin_id": "FxId",\n        "closure_id": "FxId",\n        "deadline_proof": "Interval",\n        "verifier_actor_id": "FxId",\n        "verified_no_eligible_issue": "Bool",\n        "occurrence": "?IssueOccurrence"\n      },\n      "cross_constraints": "Either independently verified valid occurrence or no valid issue and deadline closure; malformed claimed issue integrity HOLD"\n    },\n    "PredictionPoint": {\n      "closed": true,\n      "required_fields": {\n        "day": "Day",\n        "point_decimal": "Decimal",\n        "kind": "=FX_MODEL_POINT"\n      },\n      "cross_constraints": "Fixture placeholder only, no anchor/actual/fallback"\n    },\n    "ForecastRow": {\n      "closed": true,\n      "required_fields": {\n        "key_id": "Hash",\n        "origin_id": "FxId",\n        "key": "ForecastKey",\n        "status": "ForecastStatus",\n        "reason": "?HoldReason",\n        "occurrence_id": "?FxId",\n        "input_view_sha": "?Hash",\n        "fit_view_sha": "?Hash",\n        "model_fixture_sha": "?Hash",\n        "knowledge_decisions_sha": "?Hash",\n        "prediction_path": "[PredictionPoint;0;31;day]",\n        "prediction_path_sha": "?Hash",\n        "row_digest": "Hash"\n      },\n      "cross_constraints": "Hash canonical row excluding row_digest; issued exact pointers/path; held no numeric knowledge_decisions_sha is preissue only; row never includes final actual certificate. Final Occurrence and IssueTrust bind certificate after I."\n    },\n    "LabelComponent": {\n      "closed": true,\n      "required_fields": {\n        "component": "ComponentIdentity",\n        "cell_status": "ResolverStatus",\n        "source_sha": "?Hash",\n        "admission_id": "?Hash",\n        "observation_decimal": "?Decimal",\n        "label_view_sha": "Hash"\n      },\n      "cross_constraints": ""\n    },\n    "LabelRow": {\n      "closed": true,\n      "required_fields": {\n        "key_id": "Hash",\n        "key": "ForecastKey",\n        "status": "LabelStatus",\n        "reason": "?HoldReason",\n        "occurrence_id": "?FxId",\n        "label_scope_id": "FxId",\n        "label_cutoff_L": "Tick",\n        "label_vintage_policy": "=LATEST_AUTHORITY_RESOLVED_AT_FX_CUTOFF",\n        "label_prefix_digest": "Hash",\n        "label_view_sha": "Hash",\n        "knowledge_at_freeze_sha": "?Hash",\n        "components": "[LabelComponent;0;30;component.day]",\n        "row_digest": "Hash"\n      },\n      "cross_constraints": "Exact key/freeze/vintage; eligible complete observed components; held no numeric output; never-issued eligible labels no fake issue Issued key freeze-knowledge digest binds actual issue certificate; never-issued independent labels require no K/issue view or certificate."\n    },\n    "IssueLedger": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-ISSUE-LEDGER-1.1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "authority_sha": "Hash",\n        "grid_sha": "Hash",\n        "origins": "[OriginTerminalClosure;1;32;origin_id]",\n        "forecast_rows": "[ForecastRow;0;128;key_id]"\n      },\n      "cross_constraints": ""\n    },\n    "IssueTrust": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-ISSUE-TRUST-1.1",\n        "authority_sha": "Hash",\n        "grid_sha": "Hash",\n        "issue_ledger_sha": "Hash",\n        "verified_origin_ids": "[FxId;1;32;SELF]",\n        "verified_occurrence_ids": "[FxId;0;32;SELF]",\n        "verified_view_seal_shas": "[Hash;0;128;SELF]",\n        "verified_model_output_shas": "[Hash;0;128;SELF]",\n        "verified_knowledge_sha": "[Hash;0;128;SELF]",\n        "verified_terminal_closure_ids": "[FxId;1;32;SELF]",\n        "verifier_actor_id": "FxId",\n        "bound_views": "[BoundView;0;128;view_sha]",\n        "same_tick_orders": "[IssueOrderProof;0;128;occurrence_id+predecessor_stage+successor_stage]",\n        "prediction_manifests": "[PredictionManifest;0;32;origin_id]",\n        "knowledge_certificates": "[IssueKnowledgeCertificate;0;32;occurrence_id]",\n        "verified_knowledge_certificate_shas": "[Hash;0;32;SELF]"\n      },\n      "cross_constraints": "Externally pinned fixture proof. Exactly one preissue K decision and independent actual-through-I certificate per valid occurrence; bound_views exact issued-occurrence FEATURE/FIT view set (can be empty if all origins independently missed). No invented/extra unreferenced view; verified_view_seal_shas exact canonical BoundView hashes. No actual model."\n    },\n    "LabelLedger": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-LABEL-LEDGER-1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "authority_sha": "Hash",\n        "grid_sha": "Hash",\n        "labels": "[LabelRow;0;128;key_id]"\n      },\n      "cross_constraints": ""\n    },\n    "LabelTrust": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-LABEL-TRUST-1",\n        "authority_sha": "Hash",\n        "grid_sha": "Hash",\n        "label_ledger_sha": "Hash",\n        "verified_label_scope_ids": "[FxId;0;128;SELF]",\n        "verified_label_view_shas": "[Hash;0;128;SELF]",\n        "verified_label_prefix_shas": "[Hash;0;128;SELF]",\n        "verified_knowledge_at_freeze_shas": "[Hash;0;128;SELF]",\n        "verified_end_and_closure_key_ids": "[Hash;0;128;SELF]",\n        "verifier_actor_id": "FxId",\n        "scope_proofs": "[LabelScopeProof;0;128;label_scope_id]"\n      },\n      "cross_constraints": "Independent target end/freeze/role proof"\n    },\n    "StatusCrossCount": {\n      "closed": true,\n      "required_fields": {\n        "forecast_status": "ForecastStatus",\n        "label_status": "LabelStatus",\n        "count": "Count"\n      },\n      "cross_constraints": ""\n    },\n    "CountResult": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-COUNT-RESULT-1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "authority_sha": "Hash",\n        "grid_sha": "Hash",\n        "N_expected": "Count",\n        "N_forecast_terminal_recorded": "Count",\n        "N_label_terminal_recorded": "Count",\n        "N_issued_eligible": "Count",\n        "N_label_eligible": "Count",\n        "N_scored": "Count",\n        "N_unscored": "Count",\n        "missing_forecast_keys": "[Hash;0;128;SELF]",\n        "missing_label_keys": "[Hash;0;128;SELF]",\n        "invalid_expected_keys": "[Hash;0;128;SELF]",\n        "unexpected_forecast_keys": "[Hash;0;128;SELF]",\n        "unexpected_label_keys": "[Hash;0;128;SELF]",\n        "cross_tab": "[StatusCrossCount;0;64;ENUM_ORDER]",\n        "disposition": "ScoreDisposition",\n        "mae": "=null",\n        "rmse": "=null",\n        "duplicate_forecast_keys": "[Hash;0;128;SELF]",\n        "duplicate_label_keys": "[Hash;0;128;SELF]",\n        "forecast_ledger_parse_valid": "Bool",\n        "label_ledger_parse_valid": "Bool"\n      },\n      "cross_constraints": "Counts only; structural HOLD diagnostic, no metrics; expected denominator fixed Invalid grid N_scored=0 (no verified primary scored intersection), N_unscored=N_expected, other terminal/eligible counts diagnostic and independently verified; parse-invalid ledger yields no verified rows for that side."\n    },\n    "StructuralHold": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-STRUCTURAL-HOLD-1",\n        "namespace": "Namespace",\n        "status": "=FICTIONAL_STRUCTURAL_HOLD",\n        "reason": "StructuralReason"\n      },\n      "cross_constraints": "Fixed reason only; no raw or partial numeric output"\n    },\n    "FitScope": {\n      "closed": true,\n      "required_fields": {\n        "fit_scope_id": "FxId",\n        "origin_id": "FxId",\n        "F": "Tick",\n        "allowed_cells": "[CellIdentity;1;512;series_id_then_printed_day]"\n      },\n      "cross_constraints": "Exact separate TARGET_LABEL historical training fixture partition; F<=O; each allowed cell target interval exclusive end proved before eligible label review/admission, whose anchors strictly<F."\n    },\n    "FixturePrecommit": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-PRECOMMIT-1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "protocol_design_sha": "Hash",\n        "schema_catalog_sha": "Hash",\n        "registry_sha": "Hash",\n        "grid_sha": "Hash",\n        "policy_sha": "Hash",\n        "clock_id": "FxId",\n        "owner_fixture_actor_id": "FxId",\n        "precommit_seal": "Interval",\n        "fit_scopes": "[FitScope;0;32;fit_scope_id]"\n      },\n      "cross_constraints": "Symbolic fixture independent authority, not actual 30-origin readiness. Exact canonical digest pinned in authority; sealed before every O and applicable collection/role operation."\n    },\n    "FreezeKnowledgeRegister": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-FREEZE-KNOWLEDGE-1.1",\n        "namespace": "Namespace",\n        "study_id": "FxId",\n        "key_id": "Hash",\n        "occurrence_id": "FxId",\n        "issue_bracket": "Interval",\n        "L": "Tick",\n        "issued_register_sha": "Hash",\n        "witnesses": "[KnowledgeWitness;0;512;witness_id]",\n        "inventory": "[WitnessInventory;1;30;series_id_then_day_then_report_key_id]",\n        "issued_knowledge_decisions_sha": "Hash",\n        "actual_knowledge_certificate_sha": "Hash"\n      },\n      "cross_constraints": "Only issued key; carries all original and newly trusted witnesses as of L; no price payload; cannot replace original issue register Bind exact issued preissue register/decision and actual-through-I certificate digest, actual I bracket; new evidence proofs before L, prior witnesses preserved."\n    },\n    "FreezeKnowledgeTrust": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-FREEZE-KNOWLEDGE-TRUST-1.1",\n        "authority_sha": "Hash",\n        "register_sha": "Hash",\n        "key_id": "Hash",\n        "occurrence_id": "FxId",\n        "L": "Tick",\n        "issued_register_sha": "Hash",\n        "inventory_sha": "Hash",\n        "all_witness_ids": "[FxId;0;512;SELF]",\n        "witness_proof_shas": "[Hash;0;512;SELF]",\n        "closure_evidence_id": "FxId",\n        "verifier_actor_id": "FxId",\n        "complete_verified": "=true",\n        "witness_proofs": "[KnowledgeWitnessProof;0;512;witness_id]",\n        "issued_knowledge_decisions_sha": "Hash",\n        "actual_knowledge_certificate_sha": "Hash"\n      },\n      "cross_constraints": "Externally pinned exact label-freeze knowledge metadata proof; all new event/seal/anchor upper<L; original witnesses retained unchanged Bind exact issued preissue register/decision and actual-through-I certificate digest, actual I bracket; new evidence proofs before L, prior witnesses preserved."\n    },\n    "FreezeKnowledgeDecision": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-FREEZE-KNOWLEDGE-DECISION-1.1",\n        "study_id": "FxId",\n        "key_id": "Hash",\n        "occurrence_id": "FxId",\n        "L": "Tick",\n        "issued_register_sha": "Hash",\n        "freeze_register_sha": "Hash",\n        "trust_sha": "Hash",\n        "decision": "KnowledgeDecision",\n        "reason": "?HoldReason",\n        "witness_ids": "[FxId;0;512;SELF]",\n        "issued_knowledge_decisions_sha": "Hash",\n        "actual_knowledge_certificate_sha": "Hash"\n      },\n      "cross_constraints": "Known/possible previously available held; never rewrite issue Bind exact issued preissue register/decision and actual-through-I certificate digest, actual I bracket; new evidence proofs before L, prior witnesses preserved."\n    },\n    "BoundView": {\n      "closed": true,\n      "required_fields": {\n        "view_sha": "Hash",\n        "purpose": "ViewPurpose",\n        "scope_id": "FxId",\n        "C": "Tick",\n        "prefix_digest": "Hash",\n        "seal": "Interval",\n        "anchor_observed": "Interval"\n      },\n      "cross_constraints": "Independent exact view receipt pin, purpose/cutoff and actual mock derived times"\n    },\n    "IssueOrderProof": {\n      "closed": true,\n      "required_fields": {\n        "occurrence_id": "FxId",\n        "predecessor_stage": "IssueStage",\n        "successor_stage": "IssueStage",\n        "same_tick": "Tick",\n        "verified": "=true"\n      },\n      "cross_constraints": "Named stage predecessor effective trusted upper includes relevant seal/anchor; successor lower actual start or next attested stage; equality only exact independent proof; no overlap."\n    },\n    "RowDigestBinding": {\n      "closed": true,\n      "required_fields": {\n        "key_id": "Hash",\n        "row_digest": "Hash"\n      },\n      "cross_constraints": ""\n    },\n    "PredictionManifest": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-PREDICTION-MANIFEST-1",\n        "study_id": "FxId",\n        "origin_id": "FxId",\n        "grid_sha": "Hash",\n        "occurrence_id": "FxId",\n        "issued_rows": "[RowDigestBinding;1;128;key_id]"\n      },\n      "cross_constraints": "Canonical digest pins only issued output rows frozen before actual occurrence; full terminal ledger includes held after closure. No hash cycle: occurrence object references manifest; row references symbolic occurrence ID. Issued row hashes bind preissue K only; freeze before actual issue. Certificate references frozen manifest later, not vice versa."\n    },\n    "LabelScopeProof": {\n      "closed": true,\n      "required_fields": {\n        "label_scope_id": "FxId",\n        "L": "Tick",\n        "view_sha": "Hash",\n        "prefix_digest": "Hash",\n        "target_end_key_ids": "[Hash;1;128;SELF]",\n        "closure_evidence_id": "FxId"\n      },\n      "cross_constraints": "Exact label scope frozen P(L), end and TARGET_LABEL authority proof; never-opened-before closure"\n    },\n    "PrefixIdentity": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-PREFIX-IDENTITY-1",\n        "authority_sha": "Hash",\n        "precommit_sha": "Hash",\n        "study_id": "FxId",\n        "purpose": "ViewPurpose",\n        "phase_id": "FxId",\n        "scope_id": "FxId",\n        "cutoff_C": "Tick",\n        "index_sha": "Hash",\n        "terminal_seq": "Count",\n        "terminal_event_id": "?Hash",\n        "closure_sha": "Hash",\n        "trust_slice_sha": "Hash"\n      },\n      "cross_constraints": "Exact role-limited semantic P(C), no raw combined bundle hash, no post-cutoff suffix objects or values."\n    },\n    "ViewCustodyReceipt": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-VIEW-CUSTODY-1",\n        "namespace": "Namespace",\n        "raw_packet_sha": "Hash",\n        "raw_packet_bytes": "TransportBytes",\n        "prefix_digest": "Hash",\n        "view_sha": "Hash"\n      },\n      "cross_constraints": "Raw packet audit separate; no raw input bytes or future object handles embedded in semantic view."\n    },\n    "FeatureView": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-FEATURE-VIEW-1",\n        "study_id": "FxId",\n        "purpose": "=FEATURE",\n        "phase_id": "FxId",\n        "scope_id": "FxId",\n        "C": "Tick",\n        "authority_sha": "Hash",\n        "precommit_sha": "Hash",\n        "grid_sha": "Hash",\n        "registry_sha": "Hash",\n        "prefix_digest": "Hash",\n        "rows": "[FeatureRow;0;65536;series_id_then_printed_day]"\n      },\n      "cross_constraints": "Only eligible history input values, no label-role payload access; synthetic no model-ready export."\n    },\n    "ObservedLabelRow": {\n      "closed": true,\n      "required_fields": {\n        "cell": "CellIdentity",\n        "status": "ResolverStatus",\n        "actual_decimal": "?Decimal",\n        "is_observed": "Bool",\n        "source_sha": "?Hash",\n        "candidate_id": "?FxId",\n        "admission_id": "?Hash",\n        "report_resolution_sha": "Hash"\n      },\n      "cross_constraints": "Only OBSERVED_ELIGIBLE actual and source pins nonnull, true; held null/false; no feature price."\n    },\n    "FitLabelView": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-FIT-LABEL-VIEW-1",\n        "study_id": "FxId",\n        "purpose": "=FIT_LABEL",\n        "phase_id": "FxId",\n        "scope_id": "FxId",\n        "C": "Tick",\n        "authority_sha": "Hash",\n        "precommit_sha": "Hash",\n        "grid_sha": "Hash",\n        "registry_sha": "Hash",\n        "prefix_digest": "Hash",\n        "rows": "[ObservedLabelRow;0;512;series_id_then_printed_day]"\n      },\n      "cross_constraints": "Separate historical training fixture role; no previous/current future actual score labels."\n    },\n    "OutcomeLabelView": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-OUTCOME-LABEL-VIEW-1",\n        "study_id": "FxId",\n        "purpose": "=OUTCOME_LABEL",\n        "phase_id": "FxId",\n        "scope_id": "FxId",\n        "C": "Tick",\n        "authority_sha": "Hash",\n        "precommit_sha": "Hash",\n        "grid_sha": "Hash",\n        "registry_sha": "Hash",\n        "prefix_digest": "Hash",\n        "rows": "[ObservedLabelRow;0;512;series_id_then_printed_day]"\n      },\n      "cross_constraints": "Observed target labels only under separate phase, exact target end/freeze; never early model input."\n    },\n    "ObjectReadbackProof": {\n      "closed": true,\n      "required_fields": {\n        "object_id": "FxId",\n        "content_sha": "Hash",\n        "length_bytes": "ByteCount",\n        "candidate_id": "FxId",\n        "report_key_id": "Hash",\n        "capture_event_id": "Hash",\n        "independently_verified": "=true",\n        "complete_observation": "Interval",\n        "verifier_actor_id": "FxId"\n      },\n      "cross_constraints": "Mock external readback attestation of exact capture; actual numeric row still requires allowed exact object bytes unless separately reviewed role projection permits no access (not Stage1)."\n    },\n    "TargetEndProof": {\n      "closed": true,\n      "required_fields": {\n        "cell_id": "Hash",\n        "end_tick": "Tick",\n        "proven_end_observation": "Interval",\n        "proof_id": "FxId",\n        "verifier_actor_id": "FxId",\n        "independently_verified": "=true",\n        "proof_seal": "Interval",\n        "proof_anchor": "Interval",\n        "clock_id": "FxId"\n      },\n      "cross_constraints": "Exact cell day end_tick=50*(day+1), independently trusted proof observation lower>=end_tick; observation upper<proof_seal lower, seal upper<proof_anchor lower, anchor upper<dependent role review start lower and cutoff. Exact actor/clock/role and phase; conservative strict external proof ordering, no equality/backdating."\n    },\n    "GraphCandidate": {\n      "closed": true,\n      "required_fields": {\n        "candidate_id": "FxId",\n        "content_sha": "?Hash",\n        "excluded": "Bool"\n      },\n      "cross_constraints": ""\n    },\n    "GraphClass": {\n      "closed": true,\n      "required_fields": {\n        "class_id": "Hash",\n        "member_content_shas": "[Hash;1;64;SELF]"\n      },\n      "cross_constraints": "class_id=hash canonical member_content_shas array"\n    },\n    "GraphEdge": {\n      "closed": true,\n      "required_fields": {\n        "predecessor_class_id": "Hash",\n        "successor_class_id": "Hash",\n        "resolution_event_id": "Hash"\n      },\n      "cross_constraints": ""\n    },\n    "ReportGraphDigest": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-REPORT-GRAPH-1",\n        "report_key_id": "Hash",\n        "candidates": "[GraphCandidate;0;64;candidate_id]",\n        "accepted_resolution_event_ids": "[Hash;0;128;SELF]",\n        "classes": "[GraphClass;0;64;class_id]",\n        "edges": "[GraphEdge;0;128;predecessor_class_id+successor_class_id]",\n        "maximal_class_id": "?Hash",\n        "status": "GraphStatus"\n      },\n      "cross_constraints": "Report-level resolution never itself numeric eligibility; exact canonical graph audit and fixed status."\n    },\n    "KnowledgeWitnessProof": {\n      "closed": true,\n      "required_fields": {\n        "witness_id": "FxId",\n        "witness_event_id": "Hash",\n        "verifier_actor_id": "FxId",\n        "clock_id": "FxId",\n        "evidence_seal": "Interval",\n        "evidence_anchor": "Interval",\n        "independently_verified": "=true",\n        "exact_witness_core_sha": "Hash",\n        "evidence_observation": "Interval"\n      },\n      "cross_constraints": "Independent exact canonical WitnessCore digest, same witness/event ID, authorized knowledge verifier and mock clock. Sane actual evidence observation upper<evidence seal lower; seal upper<anchor lower, anchor upper<preissue K gate seal lower or strictly<L. EXACT_TRUSTED actual availability upper<evidence observation lower; BOUNDED_POSSIBLE metadata interval not actual occurrence; strict external proof ordering subset, no equality/backdating."\n    },\n    "WitnessCore": {\n      "closed": true,\n      "required_fields": {\n        "witness_id": "FxId",\n        "channel": "KnowledgeChannel",\n        "series_id": "FxId",\n        "component_day": "Day",\n        "report_key_id": "Hash",\n        "candidate_id": "FxId",\n        "content_sha": "?Hash",\n        "kind": "WitnessKind",\n        "evidence": "TargetEvidence",\n        "availability": "?Interval",\n        "witness_event_id": "Hash"\n      },\n      "cross_constraints": "Exact price-free projection of KnowledgeWitness excluding only witness_proof_sha. All fields required. Core digest is SHA256(JCS(core)); proof depends on core, never full witness."\n    },\n    "IssueKnowledgeCertificate": {\n      "closed": true,\n      "required_fields": {\n        "schema": "=FX-ISSUE-KNOWLEDGE-CERTIFICATE-1",\n        "certificate_id": "FxId",\n        "authority_sha": "Hash",\n        "grid_sha": "Hash",\n        "origin_id": "FxId",\n        "occurrence_id": "FxId",\n        "preissue_register_sha": "Hash",\n        "preissue_trust_sha": "Hash",\n        "preissue_decisions_sha": "Hash",\n        "prediction_manifest_sha": "Hash",\n        "planned_issuance_window": "Interval",\n        "actual_issue": "Interval",\n        "observed_through": "Interval",\n        "certificate_seal": "Interval",\n        "certificate_anchor": "Interval",\n        "verifier_actor_id": "FxId",\n        "clock_id": "FxId",\n        "actual_boundary_proof_id": "FxId",\n        "no_intervening_known_or_possible_witness_verified": "=true",\n        "complete_verified": "=true"\n      },\n      "cross_constraints": "Independent actual-through-I no-gap attestation, distinct from preissue commitment. Exact actual bracket contained in planned issuance window; actual I upper<observed_through lower; observation upper<certificate seal lower; seal upper<anchor lower; anchor upper<terminal seal lower. Must bind same occurrence/origin/grid, exact frozen K register/trust/decision/output manifest, role/clock and proof. No full occurrence/terminal digest or backward dependency."\n    }\n  },\n  "event_tagged_union": {\n    "REPORT_DISCOVERY": {\n      "payload": "DiscoveryPayload",\n      "actor_roles": [\n        "COLLECTOR"\n      ],\n      "wire_role": "NONE",\n      "payload_access": "METADATA"\n    },\n    "CAPTURE_ATTEMPT": {\n      "payload": "CapturePayload",\n      "actor_roles": [\n        "COLLECTOR"\n      ],\n      "wire_role": "NONE",\n      "payload_access": "METADATA"\n    },\n    "SNAPSHOT_HELD": {\n      "payload": "SnapshotPayload",\n      "actor_roles": [\n        "COLLECTOR"\n      ],\n      "wire_role": "NONE",\n      "payload_access": "METADATA"\n    },\n    "REPORT_META_REVIEW": {\n      "payload": "MetaReviewPayload",\n      "actor_roles": [\n        "META_A",\n        "META_B"\n      ],\n      "wire_role": "NONE",\n      "payload_access": "METADATA"\n    },\n    "REPORT_META_MATCH": {\n      "payload": "MetaMatchPayload",\n      "actor_roles": [\n        "MATCHER"\n      ],\n      "wire_role": "NONE",\n      "payload_access": "METADATA"\n    },\n    "FEATURE_CELL_REVIEW": {\n      "payload": "CellReviewPayload",\n      "actor_roles": [\n        "CELL_A",\n        "CELL_B"\n      ],\n      "wire_role": "FEATURE",\n      "payload_access": "FEATURE_ONLY"\n    },\n    "FEATURE_CELL_MATCH": {\n      "payload": "CellMatchPayload",\n      "actor_roles": [\n        "MATCHER"\n      ],\n      "wire_role": "FEATURE",\n      "payload_access": "FEATURE_ONLY"\n    },\n    "FIT_CELL_REVIEW": {\n      "payload": "CellReviewPayload",\n      "actor_roles": [\n        "CELL_A",\n        "CELL_B"\n      ],\n      "wire_role": "TARGET_LABEL",\n      "payload_access": "FIT_LABEL_ONLY"\n    },\n    "FIT_CELL_MATCH": {\n      "payload": "CellMatchPayload",\n      "actor_roles": [\n        "MATCHER"\n      ],\n      "wire_role": "TARGET_LABEL",\n      "payload_access": "FIT_LABEL_ONLY"\n    },\n    "OUTCOME_CELL_REVIEW": {\n      "payload": "CellReviewPayload",\n      "actor_roles": [\n        "CELL_A",\n        "CELL_B"\n      ],\n      "wire_role": "TARGET_LABEL",\n      "payload_access": "OUTCOME_LABEL_ONLY"\n    },\n    "OUTCOME_CELL_MATCH": {\n      "payload": "CellMatchPayload",\n      "actor_roles": [\n        "MATCHER"\n      ],\n      "wire_role": "TARGET_LABEL",\n      "payload_access": "OUTCOME_LABEL_ONLY"\n    },\n    "REPORT_PROOF_REVIEW": {\n      "payload": "ProofReviewPayload",\n      "actor_roles": [\n        "PROOF_A",\n        "PROOF_B"\n      ],\n      "wire_role": "NONE",\n      "payload_access": "METADATA_OR_ROLE_EQUIVALENCE_REFS"\n    },\n    "REPORT_RESOLUTION": {\n      "payload": "ResolutionPayload",\n      "actor_roles": [\n        "RESOLVER"\n      ],\n      "wire_role": "NONE",\n      "payload_access": "METADATA_OR_ROLE_EQUIVALENCE_REFS"\n    },\n    "FEATURE_ADMISSION": {\n      "payload": "AdmissionPayload",\n      "actor_roles": [\n        "ADMITTER"\n      ],\n      "wire_role": "FEATURE",\n      "payload_access": "FEATURE_ONLY"\n    },\n    "FIT_LABEL_ADMISSION": {\n      "payload": "AdmissionPayload",\n      "actor_roles": [\n        "ADMITTER"\n      ],\n      "wire_role": "TARGET_LABEL",\n      "payload_access": "FIT_LABEL_ONLY"\n    },\n    "OUTCOME_LABEL_ADMISSION": {\n      "payload": "AdmissionPayload",\n      "actor_roles": [\n        "ADMITTER"\n      ],\n      "wire_role": "TARGET_LABEL",\n      "payload_access": "OUTCOME_LABEL_ONLY"\n    }\n  }\n}\n'
if sha256(_CATALOG_BYTES).hexdigest() != SCHEMA_CATALOG_SHA:
    raise RuntimeError("Pinned fixture catalog mismatch")
_CATALOG = json.loads(_CATALOG_BYTES)
_LIMITS = _CATALOG["limits"]
_SAFE = (1 << 53) - 1
_HASH_RE = re.compile(r"^[0-9a-f]{64}$")
_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_INT_RE = re.compile(r"^(?:0|-?[1-9][0-9]*)$")
_CONTEXT_SEAL = object()
_FX_ONLY = "FX_ONLY"


class ReceiptHold(ValueError):
    """Fixed schema StructuralReason only; never include untrusted data."""


def _need(ok, reason="SCHEMA_MISMATCH"):
    if not ok:
        raise ReceiptHold(reason)


def _digest(raw):
    return sha256(raw).hexdigest()


def _hash(value):
    _need(type(value) is str and _HASH_RE.fullmatch(value) is not None)
    return value


def _reject_number(_):
    raise ReceiptHold("INVALID_JSON")


def _strict_int(token):
    _need(_INT_RE.fullmatch(token) is not None and len(token) <= 17, "INVALID_JSON")
    v = int(token)
    _need(-_SAFE <= v <= _SAFE, "INVALID_JSON")
    return v


def _unique(pairs):
    out = {}
    for key, value in pairs:
        _need(key not in out, "INVALID_JSON")
        out[key] = value
    return out


def _lexical_bounds(text, depth_limit, node_limit, string_limit):
    """Bound nesting, token count and raw string before json.loads allocates."""
    stack = []
    nodes = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in " \r\n\t,:":
            i += 1
            continue
        if ch in "{[":
            nodes += 1
            stack.append(ch)
            _need(len(stack) <= depth_limit, "RESOURCE_LIMIT")
            i += 1
        elif ch in "}]":
            _need(bool(stack) and stack[-1] == ("{" if ch == "}" else "["), "INVALID_JSON")
            stack.pop()
            i += 1
        elif ch == '"':
            nodes += 1
            i += 1
            start = i
            while i < n:
                _need(i - start <= 12 * string_limit, "RESOURCE_LIMIT")
                if text[i] == '\\':
                    i += 2
                elif text[i] == '"':
                    break
                else:
                    i += 1
            _need(i < n, "INVALID_JSON")
            i += 1
        else:
            nodes += 1
            start = i
            while i < n and text[i] not in " \r\n\t,:{}[]\"":
                i += 1
                _need(i - start <= 64, "RESOURCE_LIMIT")
            _need(i > start, "INVALID_JSON")
        _need(nodes <= node_limit, "RESOURCE_LIMIT")
    _need(not stack, "INVALID_JSON")


def _check_domain(value, depth_limit=32, node_limit=65536, string_limit=256):
    """Restricted wire domain; bool distinct from int, closed ASCII property names."""
    stack = [(value, 0)]
    nodes = 0
    while stack:
        current, depth = stack.pop()
        nodes += 1
        _need(nodes <= node_limit and depth <= depth_limit, "RESOURCE_LIMIT")
        t = type(current)
        if t is dict:
            _need(nodes + len(stack) + 2 * len(current) <= node_limit, "RESOURCE_LIMIT")
            for key, item in current.items():
                _need(type(key) is str and _KEY_RE.fullmatch(key) is not None,
                      "SCHEMA_UNSUPPORTED")
                _need(len(key.encode("ascii")) <= string_limit, "RESOURCE_LIMIT")
                # Count the property name as a node, just as lexical scanner.
                nodes += 1
                stack.append((item, depth + 1))
        elif t is list:
            _need(nodes + len(stack) + len(current) <= node_limit, "RESOURCE_LIMIT")
            stack.extend((item, depth + 1) for item in current)
        elif t is str:
            try:
                raw = current.encode("utf-8", errors="strict")
            except UnicodeError:
                raise ReceiptHold("INVALID_JSON") from None
            _need(len(raw) <= string_limit, "RESOURCE_LIMIT")
        elif t is int:
            _need(-_SAFE <= current <= _SAFE, "INVALID_JSON")
        else:
            _need(t is bool or current is None, "SCHEMA_UNSUPPORTED")


def _parse(raw, *, depth_limit=32, node_limit=65536, string_limit=256,
           input_limit=4194304):
    _need(type(raw) is bytes, "INVALID_JSON")
    _need(0 < len(raw) <= input_limit, "RESOURCE_LIMIT")
    _need(not raw.startswith(b"\xef\xbb\xbf"), "INVALID_JSON")
    try:
        text = raw.decode("utf-8", errors="strict")
        _lexical_bounds(text, depth_limit, node_limit, string_limit)
        value = json.loads(text, object_pairs_hook=_unique,
                           parse_int=_strict_int, parse_float=_reject_number,
                           parse_constant=_reject_number)
    except ReceiptHold:
        raise
    except (UnicodeError, ValueError, RecursionError, OverflowError):
        raise ReceiptHold("INVALID_JSON") from None
    _check_domain(value, depth_limit, node_limit, string_limit)
    return value


def canonical_bytes(value, *, byte_limit=1048576, depth_limit=32,
                    node_limit=65536, string_limit=256):
    """Exact restricted JCS subset; caller caps may only narrow hard limits."""
    _need(all(type(v) is int and 1 <= v <= maximum for v, maximum in
              ((byte_limit,1048576),(depth_limit,_LIMITS["depth"]),
               (node_limit,_LIMITS["nodes"]),(string_limit,_LIMITS["max_string_utf8_bytes"]))),
          "RESOURCE_LIMIT")
    _check_domain(value, depth_limit, node_limit, string_limit)
    try:
        raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (UnicodeError, ValueError, RecursionError, OverflowError):
        raise ReceiptHold("INVALID_JSON") from None
    _need(len(raw) <= byte_limit, "RESOURCE_LIMIT")
    return raw


def canonical_hash(value, **limits):
    return _digest(canonical_bytes(value, **limits))


def parse_canonical_fixture_json(raw):
    """Strictly parse a fictional restricted-domain JSON transport and return
    its canonical bytes, not an authorization or accepted receipt."""
    return canonical_bytes(_parse(raw))


def _literal(spec):
    token = spec[1:]
    if token == "true":
        return True
    if token == "false":
        return False
    if token == "null":
        return None
    if _INT_RE.fullmatch(token):
        return int(token)
    return token


def _path(row, path):
    for key in path.split("."):
        _need(type(row) is dict and key in row)
        row = row[key]
    return row


def _array_order(rows, order):
    if order == "event_seq_CONTIGUOUS":
        keys = [r["header"]["event_seq"] for r in rows]
        _need(keys == list(range(1, len(rows) + 1)))
        return
    if order == "CONSECUTIVE":
        _need(not rows or rows == list(range(rows[0], rows[0] + len(rows))))
        return
    if order == "SELF":
        keys = rows
    elif order == "series_id_then_printed_day":
        keys = [(r.get("cell", r)["series_id"], r.get("cell", r)["printed_day"]) for r in rows]
    elif order == "series_id_then_day_then_report_key_id":
        keys = [(r["component"]["series_id"], r["component"]["day"],
                 r["component"]["report_key_id"]) for r in rows]
    elif order == "ENUM_ORDER":
        f = _CATALOG["enums"]["ForecastStatus"]
        l = _CATALOG["enums"]["LabelStatus"]
        keys = [(f.index(r["forecast_status"]), l.index(r["label_status"])) for r in rows]
    elif "+" in order:
        keys = [tuple(_path(r, k) for k in order.split("+")) for r in rows]
    else:
        keys = [_path(r, order) for r in rows]
    _need(keys == sorted(keys) and len(set(keys)) == len(keys))


def _shape(spec, value):
    """Full catalog's closed structural shapes only, no semantic approval."""
    if spec.startswith("?"):
        if value is not None:
            _shape(spec[1:], value)
        return
    if spec.startswith("="):
        expected = _literal(spec)
        _need(type(value) is type(expected) and value == expected)
        return
    if spec.startswith("["):
        item, lo, hi, order = spec[1:-1].split(";")
        _need(type(value) is list and int(lo) <= len(value) <= int(hi))
        for v in value:
            _shape(item, v)
        _array_order(value, order)
        return
    if spec in _CATALOG["primitives"]:
        p = _CATALOG["primitives"][spec]
        if p["type"] == "integer":
            _need(type(value) is int and p["min"] <= value <= p["max"])
        elif p["type"] == "boolean":
            _need(type(value) is bool)
        elif p["type"] == "string":
            _need(type(value) is str and re.fullmatch(p["regex"], value) is not None)
            if spec == "Decimal":
                _need(value != "0")
        else:
            raise ReceiptHold("SCHEMA_UNSUPPORTED")
        return
    if spec in _CATALOG["enums"]:
        _need(type(value) is str and value in _CATALOG["enums"][spec])
        return
    if spec == "TaggedPayload":
        # Payload dispatch is allowed only within a validated EventEnvelope.
        raise ReceiptHold("SCHEMA_UNSUPPORTED")
    fields = _CATALOG["records"].get(spec, {}).get("required_fields")
    _need(fields is not None, "SCHEMA_UNSUPPORTED")
    _need(type(value) is dict and set(value) == set(fields))
    if spec == "EventEnvelope":
        _shape("EventHeader", value["header"])
        _shape("Hash", value["event_id"])
        tag = value["header"]["event_type"]
        _shape(_CATALOG["event_tagged_union"][tag]["payload"], value["payload"])
        return
    for key, field in fields.items():
        _shape(field, value[key])


def _load_shape(raw, name, policy=None):
    if policy:
        value = _parse(raw, depth_limit=policy["max_json_depth"],
                       node_limit=policy["max_nodes"])
        canonical_bytes(value, byte_limit=policy["max_canonical_bytes"],
                        depth_limit=policy["max_json_depth"], node_limit=policy["max_nodes"])
    else:
        value = _parse(raw)
        canonical_bytes(value)
    _shape(name, value)
    return value


@dataclass(frozen=True)
class FictionalAuthority:
    """Independent pinned mock authority, not real-world authorization."""
    expected_root_sha: str
    authority_bytes: bytes
    registry_bytes: bytes
    grid_bytes: bytes
    policy_bytes: bytes
    precommit_bytes: bytes
    _marker: object

    @property
    def scope_status(self):
        return "FICTIONAL_AUTHORITY_PREFLIGHT_ONLY"


def _by(rows, field):
    return {r[field]: r for r in rows}


def _scope_signature(reg):
    return tuple(reg[k] for k in ("source_lineage", "report_family", "geography", "market_scope"))


def _cell_mapping(scopes, series_id, day):
    matches = [s for s in scopes if s["key"]["printed_day"] == day
               and series_id in s["expected_series_ids"]]
    _need(len(matches) == 1, "GRID_INTEGRITY_HOLD")
    return {"report_key_id": matches[0]["report_key_id"], "series_id": series_id,
            "printed_day": day}


def _grid_semantics(registry, grid, precommit):
    entries = registry["entries"]
    rs = _by(entries, "series_id")
    _need(len(rs) == len(entries), "GRID_INTEGRITY_HOLD")
    model_keys = [tuple(r[k] for k in ("product_category", "product_name",
                  "product_variant", "commodity_origin", "model_unit")) for r in entries]
    semantic_keys = [tuple(r[k] for k in ("source_lineage", "report_family", "geography",
                     "market_scope", "method", "statistic_revision", "currency", "unit",
                     "source_cell_definition")) for r in entries]
    _need(len(set(model_keys)) == len(entries) and len(set(semantic_keys)) == len(entries),
          "GRID_INTEGRITY_HOLD")
    keys = _by(grid["keys"], "key_id")
    origins = _by(grid["origins"], "origin_id")
    scopes = grid["report_scopes"]
    scope_ids = set()
    for s in scopes:
        key = s["key"]
        _need(s["report_key_id"] == canonical_hash(key), "HASH_MISMATCH")
        signature = tuple(key[k] for k in ("source_lineage", "report_family", "geography", "market_scope"))
        expected = sorted(r["series_id"] for r in entries if _scope_signature(r) == signature)
        _need(expected and expected == s["expected_series_ids"], "GRID_INTEGRITY_HOLD")
        scope_ids.add(s["report_key_id"])
    _need(len(keys) == len(grid["keys"]) == grid["expected_key_count"], "GRID_INTEGRITY_HOLD")
    _need(len(origins) == len(grid["origins"]), "GRID_INTEGRITY_HOLD")
    needed = set()
    for origin in origins.values():
        day = origin["origin_day"]
        _need(origin["history_start_day"] <= day and day * 50 <= origin["O"] < (day + 1) * 50
              and origin["O"] <= origin["D"] and
              (origin["F"] is None or origin["F"] <= origin["O"]), "GRID_INTEGRITY_HOLD")
        expected_keys = sorted(k for k,v in keys.items() if v["key"]["origin_id"] == origin["origin_id"])
        _need(expected_keys == origin["expected_key_ids"], "GRID_INTEGRITY_HOLD")
        _need((day-origin["history_start_day"]+1)*len(rs) <= 512, "RESOURCE_LIMIT")
        for d in range(origin["history_start_day"], day+1):
            for sid in rs:
                needed.add(_cell_mapping(scopes, sid, d)["report_key_id"])
    label_scopes = {}
    for kr in keys.values():
        key = kr["key"]
        _need(key["study_id"] == grid["study_id"] and kr["key_id"] == canonical_hash(key)
              and key["origin_id"] in origins and key["series_id"] in rs,
              "GRID_INTEGRITY_HOLD")
        day = origins[key["origin_id"]]["origin_day"]
        kind = key["horizon"]
        lead = key["lead"]
        if kind == "FX_DAILY":
            _need(1 <= lead <= 30, "GRID_INTEGRITY_HOLD")
            days = [day+lead]
        elif kind == "FX_WEEKLY_D1_D7":
            _need(lead == 7, "GRID_INTEGRITY_HOLD")
            days = list(range(day+1,day+8))
        elif kind == "FX_MONTHLY_D1_D30":
            _need(lead == 30, "GRID_INTEGRITY_HOLD")
            days = list(range(day+1,day+31))
        else:
            _need(kind == "FX_MONTHLY_D0_D29" and lead == 29, "GRID_INTEGRITY_HOLD")
            days = list(range(day,day+30))
        _need(key["window"] == {"days":days,"onset":50*days[0],"end_exclusive":50*(days[-1]+1)}
              and kr["label_cutoff_L"] > key["window"]["end_exclusive"], "GRID_INTEGRITY_HOLD")
        v = (kr["label_cutoff_L"],kr["label_vintage_policy"])
        label_scopes.setdefault(kr["label_scope_id"],v)
        _need(label_scopes[kr["label_scope_id"]] == v, "GRID_INTEGRITY_HOLD")
        for d in days:
            needed.add(_cell_mapping(scopes,key["series_id"],d)["report_key_id"])
    fit_origins = set()
    for fit in precommit["fit_scopes"]:
        oid = fit["origin_id"]
        _need(oid in origins and oid not in fit_origins and origins[oid]["F"] == fit["F"],
              "GRID_INTEGRITY_HOLD")
        fit_origins.add(oid)
        for cell in fit["allowed_cells"]:
            _need(cell["series_id"] in rs and cell == _cell_mapping(scopes,cell["series_id"],cell["printed_day"])
                  and 50*(cell["printed_day"]+1) < fit["F"], "GRID_INTEGRITY_HOLD")
            needed.add(cell["report_key_id"])
    _need(fit_origins == {oid for oid,o in origins.items() if o["F"] is not None}, "GRID_INTEGRITY_HOLD")
    _need(needed == scope_ids, "GRID_INTEGRITY_HOLD")


def _interval(v, policy):
    _need(v["lo"] <= v["nominal"] <= v["hi"] and
          v["hi"]-v["lo"] <= policy["clock_max_width"], "CHRONOLOGY_INVALID")


def parse_authority(expected_root_sha, authority_bytes, registry_bytes, grid_bytes,
                    policy_bytes, precommit_bytes):
    """Trusted fixture caller supplies out-of-packet exact expected root SHA.
    Validates mock authority and grid semantics only. No actual trust or data."""
    _hash(expected_root_sha)
    a = _load_shape(authority_bytes, "FixtureAuthority")
    reg = _load_shape(registry_bytes, "Registry")
    grid = _load_shape(grid_bytes, "FixtureGrid")
    policy = _load_shape(policy_bytes, "FixturePolicy")
    pre = _load_shape(precommit_bytes, "FixturePrecommit")
    _need(canonical_hash(a) == expected_root_sha, "AUTHORITY_MISMATCH")
    _need(a["protocol_design_sha"] == pre["protocol_design_sha"] == PROTOCOL_DESIGN_SHA
          and a["schema_catalog_sha"] == pre["schema_catalog_sha"] == SCHEMA_CATALOG_SHA,
          "AUTHORITY_MISMATCH")
    study = a["study_id"]
    _need(all(x["study_id"] == study for x in (reg,grid,policy,pre)), "AUTHORITY_MISMATCH")
    for field, obj in (("registry_sha",reg),("grid_sha",grid),("policy_sha",policy)):
        _need(a[field] == pre[field] == canonical_hash(obj), "AUTHORITY_MISMATCH")
    _need(a["precommit_sha"] == canonical_hash(pre) and a["clock_id"] == pre["clock_id"],
          "AUTHORITY_MISMATCH")
    for field, limit in (("max_canonical_bytes",1048576),("max_events",4096),
                         ("max_nodes",65536),("max_objects",512),("max_expected_keys",128),
                         ("max_report_candidates",64),("max_json_depth",32)):
        _need(1 <= policy[field] <= limit, "RESOURCE_LIMIT")
    _need(0 <= policy["clock_max_width"] <= 5 and grid["expected_key_count"] <= policy["max_expected_keys"],
          "RESOURCE_LIMIT")
    grants = {g["actor_id"]:g["actor_role"] for g in a["actor_grants"]}
    _need(len(grants)==len(a["actor_grants"]) and grants.get(pre["owner_fixture_actor_id"])=="OWNER_FIXTURE"
          and {"CLOCK_VERIFIER","PREFIX_VERIFIER","KNOWLEDGE_VERIFIER"} <= set(grants.values()),
          "AUTHORITY_MISMATCH")
    _interval(pre["precommit_seal"],policy)
    for origin in grid["origins"]:
        _need(pre["precommit_seal"]["hi"] < origin["O"] and
              (origin["F"] is None or pre["precommit_seal"]["hi"]<origin["F"]),
              "CHRONOLOGY_INVALID")
    for obj in (a,reg,grid,policy,pre):
        canonical_bytes(obj,byte_limit=policy["max_canonical_bytes"],
                        depth_limit=policy["max_json_depth"],node_limit=policy["max_nodes"])
    _grid_semantics(reg,grid,pre)
    return FictionalAuthority(expected_root_sha,canonical_bytes(a),canonical_bytes(reg),
                              canonical_bytes(grid),canonical_bytes(policy),canonical_bytes(pre),_CONTEXT_SEAL)


def _context(ctx):
    _need(type(ctx) is FictionalAuthority and ctx._marker is _CONTEXT_SEAL, "AUTHORITY_MISMATCH")
    # Recompute all independent pins instead of accepting forged/mutated context.
    checked = parse_authority(ctx.expected_root_sha,ctx.authority_bytes,ctx.registry_bytes,
                              ctx.grid_bytes,ctx.policy_bytes,ctx.precommit_bytes)
    _need(checked == ctx, "AUTHORITY_MISMATCH")
    return tuple(json.loads(v) for v in (ctx.authority_bytes,ctx.registry_bytes,
                                         ctx.grid_bytes,ctx.policy_bytes,ctx.precommit_bytes))


@dataclass(frozen=True)
class EnvelopePreflight:
    purpose: str
    scope_id: str
    prefix_digest: str
    packet_sha256: str
    event_count: int
    open_count: int
    object_count: int
    candidate_count: int
    status: str = "FICTIONAL_ENVELOPE_PREFLIGHT_ONLY"
    observation_eligibility_established: bool = False


def _phase_scope(purpose, packet, reg, grid, pre):
    origins = _by(grid["origins"],"origin_id")
    scopes = grid["report_scopes"]
    cells = {}
    if purpose == "FEATURE":
        o = origins.get(packet["origin_id"])
        _need(o is not None, "ROLE_ACCESS_DENIED")
        scope = o["origin_id"]; C=o["O"]
        for d in range(o["history_start_day"],o["origin_day"]+1):
            for r in reg["entries"]:
                cell = _cell_mapping(scopes,r["series_id"],d)
                cells[canonical_hash(cell)] = cell
    elif purpose == "FIT_LABEL":
        fits=_by(pre["fit_scopes"],"fit_scope_id")
        f=fits.get(packet["fit_scope_id"])
        _need(f is not None and f["origin_id"] == packet["origin_id"],"ROLE_ACCESS_DENIED")
        scope=f["fit_scope_id"];C=f["F"]
        cells={canonical_hash(x):x for x in f["allowed_cells"]}
    else:
        scope=packet["label_scope_id"]
        selected=[r for r in grid["keys"] if r["label_scope_id"]==scope]
        _need(bool(selected),"ROLE_ACCESS_DENIED")
        C=selected[0]["label_cutoff_L"]
        for r in selected:
            for d in r["key"]["window"]["days"]:
                cell=_cell_mapping(scopes,r["key"]["series_id"],d)
                cells[canonical_hash(cell)]=cell
    return scope,C,cells


def _times(times, policy, C):
    for v in times.values():
        _interval(v,policy)
    s,c,r,a=(times[k] for k in ("start","complete","seal","anchor_observed"))
    _need(s["hi"]<=c["lo"] and c["hi"]<=r["lo"] and r["hi"]<=a["lo"] and a["hi"]<C,
          "CHRONOLOGY_INVALID")


def _open_edge_preflight(tag, payload, hd, seen, opened, prior_candidates):
    """Exact direct reference identities for common event types; report proof
    graph completeness and cell-match semantic eligibility remain Stage1B."""
    deps={x["event_id"] for x in hd["dependency_refs"]}
    p=payload
    if tag=="REPORT_DISCOVERY":
        needed=set()
    elif tag=="CAPTURE_ATTEMPT":
        d=prior_candidates.get(p["candidate_id"])
        _need(d is not None,"DEPENDENCY_INVALID")
        needed={d}
        q=opened[d]["payload"]
        _need(q["report_key_id"]==p["report_key_id"],"DEPENDENCY_INVALID")
        vals=(p["object_id"],p["content_sha"],p["length_bytes"],p["complete_observation"])
        if p["result"]=="COMPLETE_SUCCESS":
            _need(all(v is not None for v in vals) and
                  (q["known_content_sha"] is None or q["known_content_sha"]==p["content_sha"]),
                  "DEPENDENCY_INVALID")
        else:
            _need(all(v is None for v in vals),"DEPENDENCY_INVALID")
    elif tag=="SNAPSHOT_HELD":
        needed={p["capture_event_id"]}
        q=opened.get(p["capture_event_id"])
        _need(q is not None and q["header"]["event_type"]=="CAPTURE_ATTEMPT" and
              q["payload"]["result"]=="COMPLETE_SUCCESS" and
              all(q["payload"][k]==p[k] for k in ("candidate_id","report_key_id","content_sha","object_id")),
              "DEPENDENCY_INVALID")
    elif tag=="REPORT_META_REVIEW":
        needed={p["snapshot_event_id"]}
        q=opened.get(p["snapshot_event_id"])
        _need(q is not None and q["header"]["event_type"]=="SNAPSHOT_HELD" and
              all(q["payload"][k]==p[k] for k in ("candidate_id","report_key_id","content_sha")),
              "DEPENDENCY_INVALID")
    elif tag in ("REPORT_META_MATCH","FEATURE_CELL_MATCH","FIT_CELL_MATCH","OUTCOME_CELL_MATCH"):
        needed={p["review_A"],p["review_B"]}
        rt=tag.replace("_MATCH","_REVIEW")
        q=opened.get(p["review_A"]);z=opened.get(p["review_B"])
        _need(len(needed)==2 and q is not None and z is not None and
              q["header"]["event_type"]==rt and z["header"]["event_type"]==rt and
              q["payload"]["slot"]=="A" and z["payload"]["slot"]=="B" and
              q["header"]["actor_id"]!=z["header"]["actor_id"],"DEPENDENCY_INVALID")
    elif tag in ("FEATURE_CELL_REVIEW","FIT_CELL_REVIEW","OUTCOME_CELL_REVIEW"):
        needed={p["meta_match_event_id"]}
        q=opened.get(p["meta_match_event_id"])
        _need(q is not None and q["header"]["event_type"]=="REPORT_META_MATCH",
              "DEPENDENCY_INVALID")
    elif tag=="REPORT_RESOLUTION":
        needed={p["proof_A"],p["proof_B"]}
        q=opened.get(p["proof_A"]);z=opened.get(p["proof_B"])
        _need(len(needed)==2 and q is not None and z is not None and
              q["header"]["event_type"]==z["header"]["event_type"]=="REPORT_PROOF_REVIEW" and
              q["payload"]["slot"]=="A" and z["payload"]["slot"]=="B" and
              q["header"]["actor_id"]!=z["header"]["actor_id"],"DEPENDENCY_INVALID")
    elif tag in ("FEATURE_ADMISSION","FIT_LABEL_ADMISSION","OUTCOME_LABEL_ADMISSION"):
        needed={p["match_event_id"],*p["applicable_resolution_event_ids"]}
        rt={"FEATURE_ADMISSION":"FEATURE_CELL_MATCH","FIT_LABEL_ADMISSION":"FIT_CELL_MATCH",
            "OUTCOME_LABEL_ADMISSION":"OUTCOME_CELL_MATCH"}[tag]
        q=opened.get(p["match_event_id"])
        _need(q is not None and q["header"]["event_type"]==rt,"DEPENDENCY_INVALID")
        for rid in p["applicable_resolution_event_ids"]:
            _need(rid in opened and opened[rid]["header"]["event_type"]=="REPORT_RESOLUTION",
                  "DEPENDENCY_INVALID")
        adm="ADMITTED_FEATURE" if tag=="FEATURE_ADMISSION" else "ADMITTED_TARGET_LABEL"
        _need(p["decision"] in ("HELD",adm),"ROLE_ACCESS_DENIED")
    else:
        # Relation assertion edges require the later complete report resolver.
        _need(tag=="REPORT_PROOF_REVIEW","SCHEMA_MISMATCH")
        assertion=p["assertion"];needed=set()
        for candidate in (assertion["left_candidate_id"], assertion["right_candidate_id"]):
            if candidate is not None:
                d=prior_candidates.get(candidate)
                _need(d is not None,"DEPENDENCY_INVALID")
                needed.add(d)
        for pair in assertion["equivalence_pairs"]:
            needed.update((pair["left_match_event_id"],pair["right_match_event_id"]))
        _need(needed <= deps and all(d in seen for d in deps),"DEPENDENCY_INVALID")
        return
    _need(deps==needed and all(d in seen for d in deps),"DEPENDENCY_INVALID")


def _preflight(ctx, expected_trust_sha, trust_bytes, packet_bytes, purpose, packet_type, *, _return_verified=False):
    a,reg,g,policy,pre=_context(ctx)
    _hash(expected_trust_sha)
    # No generic combined packet entry point. Each caller supplies only its role.
    trust=_load_shape(trust_bytes,"PrefixTrustSlice",policy)
    _need(canonical_hash(trust)==expected_trust_sha,"AUTHORITY_MISMATCH")
    packet=_load_shape(packet_bytes,packet_type,policy)
    scope,C,cells=_phase_scope(purpose,packet,reg,g,pre)
    report_ids=sorted({x["report_key_id"] for x in cells.values()})
    index=packet["index"]; closure=trust["closure"]
    phase=packet["phase_id"]; study=a["study_id"]; authority_sha=ctx.expected_root_sha
    _need(packet["study_id"]==index["study_id"]==closure["study_id"]==study and
          packet["namespace"]==_FX_ONLY and index["purpose"]==trust["purpose"]==closure["purpose"]==purpose and
          index["phase_id"]==trust["phase_id"]==closure["phase_id"]==phase and
          index["cutoff_C"]==trust["cutoff_C"]==closure["cutoff_C"]==C and
          trust["scope_id"]==closure["scope_id"]==scope and
          authority_sha==trust["authority_sha"]==closure["authority_sha"],
          "AUTHORITY_MISMATCH")
    _need(trust["allowed_cell_ids"]==sorted(cells) and closure["expected_report_key_ids"]==report_ids,
          "PREFIX_INCOMPLETE")
    ixsha=canonical_hash(index)
    _need(trust["index_sha"]==closure["index_sha"]==ixsha,"HASH_MISMATCH")
    entries=index["entries"]
    _need(len(entries)<=policy["max_events"] and len(packet["objects"])<=policy["max_objects"],
          "RESOURCE_LIMIT")
    terminal=entries[-1]["event_id"] if entries else None
    _need(index["terminal_seq"]==closure["terminal_seq"]==len(entries)
          and index["terminal_event_id"]==closure["terminal_event_id"]==terminal,"PREFIX_INCOMPLETE")
    grants={r["actor_id"]:r["actor_role"] for r in a["actor_grants"]}
    _need(grants.get(closure["verifier_actor_id"])=="PREFIX_VERIFIER","AUTHORITY_MISMATCH")
    actors=_by(trust["actors"],"event_id");clocks=_by(trust["clocks"],"event_id")
    ids=[r["event_id"] for r in entries]
    _need(len(ids)==len(set(ids)) and set(ids)==set(actors)==set(clocks),"PREFIX_INCOMPLETE")
    _need(len({x["attestation_id"] for x in actors.values()})==len(actors) and
          len({x["clock_evidence_id"] for x in clocks.values()})==len(clocks),"AUTHORITY_MISMATCH")
    opids=sorted(r["event_id"] for r in entries if r["projection"]=="OPEN")
    opaque=sorted(r["event_id"] for r in entries if r["projection"]=="OPAQUE")
    _need(closure["open_event_ids"]==opids and closure["opaque_event_ids"]==opaque and
          trust["opaque_verified_event_ids"]==opaque,"PREFIX_INCOMPLETE")
    opened=_by(packet["open_envelopes"],"event_id")
    _need(len(opened)==len(packet["open_envelopes"]) and sorted(opened)==opids,"PREFIX_INCOMPLETE")
    orders={(r["predecessor_event_id"],r["successor_event_id"]):r["same_tick"] for r in trust["same_tick_orders"]}
    used=set(); seen={}; previous=None
    candidate_sets={r:[] for r in report_ids}
    prior_events={}
    open_attempt_ids=set()
    role_access={"FEATURE":"FEATURE_ONLY","FIT_LABEL":"FIT_LABEL_ONLY","OUTCOME_LABEL":"OUTCOME_LABEL_ONLY"}[purpose]
    for seq,row in enumerate(entries,1):
        hd=row["header"];eid=row["event_id"];at=actors[eid];clk=clocks[eid]
        tag=hd["event_type"];rule=_CATALOG["event_tagged_union"][tag]
        _need(hd["study_id"]==study and hd["protocol_sha"]==PROTOCOL_DESIGN_SHA and
              hd["precommit_sha"]==a["precommit_sha"] and hd["event_seq"]==seq and
              hd["previous_event_id"]==previous,"DEPENDENCY_INVALID")
        _need(hd["wire_role"]==rule["wire_role"] and hd["actor_role"] in rule["actor_roles"] and
              grants.get(hd["actor_id"])==hd["actor_role"] and at["actor_id"]==hd["actor_id"] and
              at["actor_role"]==hd["actor_role"] and at["attestation_id"]==hd["actor_attestation_id"] and
              clk["clock_evidence_id"]==hd["clock_evidence_id"] and clk["clock_id"]==a["clock_id"] and
              clk["times"]==hd["times"],"AUTHORITY_MISMATCH")
        _times(hd["times"],policy,C)
        _need(pre["precommit_seal"]["hi"]<hd["times"]["start"]["lo"],"CHRONOLOGY_INVALID")
        for dep in hd["dependency_refs"]:
            old=seen.get(dep["event_id"])
            _need(old is not None and dep["event_type"]==old["header"]["event_type"] and
                  dep["payload_sha"]==old["payload_sha"] and dep["wire_role"]==old["header"]["wire_role"],
                  "DEPENDENCY_INVALID")
            hi=old["header"]["times"]["seal"]["hi"];lo=hd["times"]["start"]["lo"]
            _need(hi<=lo,"CHRONOLOGY_INVALID")
            if hi==lo:
                pair=(dep["event_id"],eid)
                _need(orders.get(pair)==lo,"CHRONOLOGY_INVALID")
                used.add(pair)
        if row["projection"]=="OPEN":
            env=opened[eid];p=env["payload"]
            _need(env["header"]==hd and canonical_hash(p)==row["payload_sha"] and
                  canonical_hash({"header":hd,"payload":p})==eid,"HASH_MISMATCH")
            _need(rule["payload_access"] in ("METADATA","METADATA_OR_ROLE_EQUIVALENCE_REFS",role_access),
                  "ROLE_ACCESS_DENIED")
            if "purpose" in p:
                _need(p["purpose"]==purpose,"ROLE_ACCESS_DENIED")
            rk=p.get("report_key_id",p.get("cell",{}).get("report_key_id",p.get("assertion",{}).get("report_key_id")))
            _need(rk in candidate_sets,"ROLE_ACCESS_DENIED")
            if "cell" in p:
                _need(canonical_hash(p["cell"]) in cells,"ROLE_ACCESS_DENIED")
            if "slot" in p:
                _need(hd["actor_role"].endswith("_"+p["slot"]),"AUTHORITY_MISMATCH")
            _open_edge_preflight(tag,p,hd,seen,opened,prior_events)
            if tag=="REPORT_DISCOVERY":
                cid=p["candidate_id"]
                _need(hd["dependency_refs"]==[] and cid not in prior_events,"DEPENDENCY_INVALID")
                candidate_sets[rk].append(cid);prior_events[cid]=eid
            elif tag=="CAPTURE_ATTEMPT":
                # Unique visible attempt identity across this closed prefix.
                # OPAQUE attempt payloads remain unopened, independently pinned.
                attempt=p["attempt_id"]
                _need(attempt not in open_attempt_ids,"DEPENDENCY_INVALID")
                open_attempt_ids.add(attempt)
            # Exact event envelope and prior typed dependency checks only.
            # Required semantic edge sets and report/cell proofs are Stage1B.
        seen[eid]=row
        previous=eid
    _need(set(orders)==used,"CHRONOLOGY_INVALID")
    scoped=[{"report_key_id":k,"candidate_ids":sorted(v)} for k,v in sorted(candidate_sets.items())]
    _need(all(len(x["candidate_ids"])<=policy["max_report_candidates"] for x in scoped),"RESOURCE_LIMIT")
    _need(scoped==closure["candidate_sets"] and canonical_hash(scoped)==closure["collector_inventory_sha"],"PREFIX_INCOMPLETE")
    permits=_by(trust["object_permits"],"object_id");objects=_by(packet["objects"],"object_id")
    _need(set(objects)==set(permits),"ALLOWLIST_MISMATCH")
    for oid,p in permits.items():
        _need(p["access"] in ("METADATA",role_access) and p["kind"] in ("REPORT","PROOF")
              and p["scope_report_key_id"] in candidate_sets and p["scope_day"] is not None,
              "ROLE_ACCESS_DENIED")
        report=next(r for r in g["report_scopes"] if r["report_key_id"]==p["scope_report_key_id"])
        _need(p["scope_day"]==report["key"]["printed_day"] and
              (p["scope_series_id"] is None or canonical_hash({"report_key_id":p["scope_report_key_id"],
               "series_id":p["scope_series_id"],"printed_day":p["scope_day"]}) in cells),
              "ROLE_ACCESS_DENIED")
        _need((p["kind"]=="PROOF" and p["access"]=="METADATA") or
              (p["kind"]=="REPORT" and p["access"]==role_access),"ROLE_ACCESS_DENIED")
        b=objects[oid]["bytes_ascii"].encode("ascii")
        _need(len(b)<=256 and len(b)==p["length_bytes"] and _digest(b)==p["content_sha"],
              "HASH_MISMATCH")
    for env in opened.values():
        tag=env["header"]["event_type"];p=env["payload"]
        if tag=="REPORT_DISCOVERY":
            q=permits.get(p["proof_object_id"])
            _need(q is not None and q["kind"]=="PROOF" and q["access"]=="METADATA" and
                  q["scope_report_key_id"]==p["report_key_id"],"ALLOWLIST_MISMATCH")
        elif tag=="CAPTURE_ATTEMPT" and p["result"]=="COMPLETE_SUCCESS":
            # An OPEN success requires the exact role-scoped REPORT bytes;
            # independent readback is also required and bound below. A missing
            # permit AND missing object do not become a valid empty pair.
            q=permits.get(p["object_id"])
            _need(q is not None and p["object_id"] in objects and
                  q["kind"]=="REPORT" and q["access"]==role_access and
                  q["scope_report_key_id"]==p["report_key_id"] and
                  q["content_sha"]==p["content_sha"] and q["length_bytes"]==p["length_bytes"],
                  "ALLOWLIST_MISMATCH")
        elif tag=="REPORT_PROOF_REVIEW":
            ass=p["assertion"];q=permits.get(ass["proof_object_id"])
            _need(q is not None and q["kind"]=="PROOF" and q["access"]=="METADATA" and
                  q["scope_report_key_id"]==ass["report_key_id"] and
                  q["content_sha"]==ass["proof_sha"],"ALLOWLIST_MISMATCH")
    # Target-end proof access and chronology only; numeric label not opened earlier.
    proofs=_by(trust["target_end_proofs"],"cell_id")
    _need(set(proofs)==(set() if purpose=="FEATURE" else set(cells)),"ROLE_ACCESS_DENIED")
    for cid,proof in proofs.items():
        _need(proof["clock_id"]==a["clock_id"] and grants.get(proof["verifier_actor_id"])=="TERMINAL_VERIFIER",
              "AUTHORITY_MISMATCH")
        end=50*(cells[cid]["printed_day"]+1)
        for k in ("proven_end_observation","proof_seal","proof_anchor"):
            _interval(proof[k],policy)
        _need(proof["end_tick"]==end and proof["proven_end_observation"]["lo"]>=end and
              proof["proven_end_observation"]["hi"]<proof["proof_seal"]["lo"] and
              proof["proof_seal"]["hi"]<proof["proof_anchor"]["lo"] and
              proof["proof_anchor"]["hi"]<C,"CHRONOLOGY_INVALID")
        for env in opened.values():
            if env["header"]["event_type"] in ("FIT_CELL_REVIEW","OUTCOME_CELL_REVIEW") and canonical_hash(env["payload"]["cell"])==cid:
                _need(proof["proof_anchor"]["hi"]<env["header"]["times"]["start"]["lo"],"CHRONOLOGY_INVALID")
    readbacks={v["capture_event_id"]:v for v in trust["object_readbacks"]}
    _need(all(eid in readbacks for eid,ev in opened.items() if ev["header"]["event_type"]=="CAPTURE_ATTEMPT" and ev["payload"]["result"]=="COMPLETE_SUCCESS"),"ALLOWLIST_MISMATCH")
    for readback in trust["object_readbacks"]:
        cap=seen.get(readback["capture_event_id"])
        _need(cap is not None and cap["header"]["event_type"]=="CAPTURE_ATTEMPT" and
              grants.get(readback["verifier_actor_id"])=="PREFIX_VERIFIER","AUTHORITY_MISMATCH")
        _interval(readback["complete_observation"],policy)
        if readback["object_id"] in permits:
            perm=permits[readback["object_id"]]
            _need(perm["kind"]=="REPORT" and perm["scope_report_key_id"]==readback["report_key_id"] and
                  perm["content_sha"]==readback["content_sha"] and
                  perm["length_bytes"]==readback["length_bytes"],"ALLOWLIST_MISMATCH")
        _need(readback["report_key_id"] in candidate_sets and
              readback["candidate_id"] in candidate_sets[readback["report_key_id"]],
              "PREFIX_INCOMPLETE")
        rscope=next(v for v in g["report_scopes"] if v["report_key_id"]==readback["report_key_id"])
        _need(readback["complete_observation"]["hi"]//50>=rscope["key"]["printed_day"],
              "CHRONOLOGY_INVALID")
        ctimes=cap["header"]["times"]
        _need(ctimes["start"]["lo"]<=readback["complete_observation"]["lo"] and
              readback["complete_observation"]["hi"]<=ctimes["complete"]["hi"] and
              readback["complete_observation"]["hi"]<=ctimes["seal"]["lo"],"CHRONOLOGY_INVALID")
        if readback["capture_event_id"] in opened:
            p=opened[readback["capture_event_id"]]["payload"]
            _need(p["result"]=="COMPLETE_SUCCESS" and all(readback[k]==p[k] for k in
                  ("object_id","content_sha","length_bytes","candidate_id","report_key_id","complete_observation")),
                  "HASH_MISMATCH")
    prefix={"schema":"FX-PREFIX-IDENTITY-1","authority_sha":authority_sha,
            "precommit_sha":a["precommit_sha"],"study_id":study,"purpose":purpose,
            "phase_id":phase,"scope_id":scope,"cutoff_C":C,"index_sha":ixsha,
            "terminal_seq":len(entries),"terminal_event_id":terminal,
            "closure_sha":canonical_hash(closure),"trust_slice_sha":expected_trust_sha}
    receipt=EnvelopePreflight(purpose,scope,canonical_hash(prefix),_digest(packet_bytes),
                             len(entries),len(opened),len(objects),len(prior_events))
    # No public builder accepts validated context from a caller. This internal
    # tuple exists only for the single role-specific semantic reader.
    if _return_verified:
        return receipt,a,reg,g,policy,packet,trust,cells,opened,seen
    return receipt


def preflight_feature_packet(context, expected_trust_sha, trust_bytes, feature_packet_bytes):
    return _preflight(context,expected_trust_sha,trust_bytes,feature_packet_bytes,"FEATURE","FeaturePacket")


def preflight_fit_label_packet(context, expected_trust_sha, trust_bytes, fit_packet_bytes):
    return _preflight(context,expected_trust_sha,trust_bytes,fit_packet_bytes,"FIT_LABEL","FitLabelPacket")


def preflight_outcome_label_packet(context, expected_trust_sha, trust_bytes, outcome_packet_bytes):
    return _preflight(context,expected_trust_sha,trust_bytes,outcome_packet_bytes,"OUTCOME_LABEL","OutcomeLabelPacket")


def check_preissue_knowledge(context, expected_trust_sha, trust_bytes, price_free_register_bytes):
    """Fictional pre-issue decision only. Does not attest actual no-gap issuance."""
    a,reg,g,policy,pre=_context(context)
    _hash(expected_trust_sha)
    trust=_load_shape(trust_bytes,"KnowledgeTrust",policy)
    _need(canonical_hash(trust)==expected_trust_sha,"AUTHORITY_MISMATCH")
    kr=_load_shape(price_free_register_bytes,"KnowledgeRegister",policy)
    origin=_by(g["origins"],"origin_id").get(kr["origin_id"])
    _need(origin is not None and kr["study_id"]==a["study_id"] and trust["origin_id"]==origin["origin_id"]
          and trust["authority_sha"]==context.expected_root_sha and trust["register_sha"]==canonical_hash(kr)
          and trust["planned_issuance_window"]==kr["planned_issuance_window"],"AUTHORITY_MISMATCH")
    grants={r["actor_id"]:r["actor_role"] for r in a["actor_grants"]}
    _need(grants.get(trust["verifier_actor_id"])=="KNOWLEDGE_VERIFIER","AUTHORITY_MISMATCH")
    window=kr["planned_issuance_window"]
    for it in (window,trust["gate_seal"],trust["gate_anchor"]):
        _interval(it,policy)
    _need(origin["O"]<=window["lo"]<=window["hi"]<=origin["D"] and
          trust["gate_seal"]["hi"]<trust["gate_anchor"]["lo"] and
          trust["gate_anchor"]["hi"]<window["lo"],"CHRONOLOGY_INVALID")
    expected_ids=origin["expected_key_ids"]
    _need(kr["expected_key_ids"]==expected_ids,"GRID_INTEGRITY_HOLD")
    grid_keys=_by(g["keys"],"key_id")
    components={}
    for kid in expected_ids:
        k=grid_keys[kid]["key"]
        for day in k["window"]["days"]:
            cell=_cell_mapping(g["report_scopes"],k["series_id"],day)
            ident={"series_id":k["series_id"],"day":day,"report_key_id":cell["report_key_id"]}
            components[(ident["series_id"],ident["day"],ident["report_key_id"])]=ident
    inventory=kr["inventory"]
    _need([x["component"] for x in inventory]==[components[k] for k in sorted(components)] and
          trust["inventory_sha"]==canonical_hash(inventory),"PREFIX_INCOMPLETE")
    witnesses=_by(kr["witnesses"],"witness_id");proofs=_by(trust["witness_proofs"],"witness_id")
    _need(sorted(witnesses)==sorted(proofs)==trust["all_witness_ids"] and
          sorted({canonical_hash(v) for v in proofs.values()})==trust["witness_proof_shas"],
          "PREFIX_INCOMPLETE")
    seen=set()
    states={}
    for inv in inventory:
        ident=inv["component"]
        for channel,field in (("INPUT_DISCOVERY","input_channel_witness_ids"),
                              ("OUTCOME_METADATA","outcome_channel_witness_ids")):
            for wid in inv[field]:
                _need(wid in witnesses and wid not in seen,"PREFIX_INCOMPLETE")
                seen.add(wid);w=witnesses[wid];p=proofs[wid]
                _need(w["channel"]==channel and
                      (w["series_id"],w["component_day"],w["report_key_id"])==
                      (ident["series_id"],ident["day"],ident["report_key_id"]),"ROLE_ACCESS_DENIED")
                core={k:v for k,v in w.items() if k!="witness_proof_sha"}
                _shape("WitnessCore",core)
                _need(p["witness_event_id"]==w["witness_event_id"] and
                      p["exact_witness_core_sha"]==canonical_hash(core) and
                      canonical_hash(p)==w["witness_proof_sha"],"HASH_MISMATCH")
                _need(grants.get(p["verifier_actor_id"])=="KNOWLEDGE_VERIFIER" and p["clock_id"]==a["clock_id"],
                      "AUTHORITY_MISMATCH")
                for v in (p["evidence_observation"],p["evidence_seal"],p["evidence_anchor"]):
                    _interval(v,policy)
                _need(p["evidence_observation"]["hi"]<p["evidence_seal"]["lo"] and
                      p["evidence_seal"]["hi"]<p["evidence_anchor"]["lo"] and
                      p["evidence_anchor"]["hi"]<trust["gate_seal"]["lo"],"CHRONOLOGY_INVALID")
                avail=w["availability"]; evidence=w["evidence"]
                if avail is not None:_interval(avail,policy)
                if evidence=="EXACT_TRUSTED":
                    _need(w["kind"] in ("RELEASED","OBSERVED","KNOWN") and avail is not None,
                          "SCHEMA_MISMATCH")
                    _need(avail["hi"]<p["evidence_observation"]["lo"],"CHRONOLOGY_INVALID")
                    state=("KNOWN_TARGET_HELD" if avail["hi"]<=window["lo"] else
                           "ISSUE_TIME_UNCERTAIN" if avail["lo"]<=window["hi"] else "CLEAR_BOUNDED")
                elif evidence=="BOUNDED_POSSIBLE":
                    _need(w["kind"]=="PLAUSIBLE_UNRESOLVED" and avail is not None,"SCHEMA_MISMATCH")
                    state="CLEAR_BOUNDED" if avail["lo"]>window["hi"] else "ISSUE_TIME_UNCERTAIN"
                else:
                    _need(evidence=="UNRESOLVED_POSSIBLE" and w["kind"]=="PLAUSIBLE_UNRESOLVED",
                          "SCHEMA_MISMATCH")
                    state="ISSUE_TIME_UNCERTAIN"
                states[wid]=state
    _need(seen==set(witnesses),"PREFIX_INCOMPLETE")
    out=[]
    for kid in expected_ids:
        key=grid_keys[kid]["key"]
        ids=sorted(wid for wid,w in witnesses.items()
                   if w["series_id"]==key["series_id"] and w["component_day"] in key["window"]["days"])
        if any(states[i]=="KNOWN_TARGET_HELD" for i in ids):
            decision,reason="KNOWN_TARGET_HELD","KNOWN_TARGET"
        elif origin["D"]>=key["window"]["onset"]:
            decision,reason="ISSUE_TIME_UNCERTAIN","INVALID_ISSUE"
        elif any(states[i]=="ISSUE_TIME_UNCERTAIN" for i in ids):
            decision,reason="ISSUE_TIME_UNCERTAIN","KNOWN_TARGET"
        else:
            decision,reason="CLEAR_BOUNDED",None
        out.append({"key_id":kid,"decision":decision,"reason":reason,"witness_ids":ids})
    result={"schema":"FX-KNOWLEDGE-DECISIONS-1.1","study_id":a["study_id"],"origin_id":origin["origin_id"],
            "register_sha":canonical_hash(kr),"trust_slice_sha":expected_trust_sha,
            "key_decisions":out,"planned_issuance_window":window,"gate_seal":trust["gate_seal"],
            "gate_anchor":trust["gate_anchor"]}
    _shape("KnowledgeDecisionManifest",result)
    return canonical_bytes(result)

@dataclass(frozen=True)
class FictionalRoleSourceView:
    """Canonical fictional role-scoped source view and separate custody/graph
    bytes. Not an issue certificate, model-ready input or terminal label."""
    purpose: str
    view_bytes: bytes
    custody_bytes: bytes
    graph_bytes: bytes
    status: str = "FICTIONAL_ROLE_SOURCE_VIEW_ONLY"


def _core(payload):
    return tuple(payload[k] for k in ("candidate_id","content_sha","report_key_id"))


def _cell_core(payload):
    return (payload["candidate_id"],payload["content_sha"],canonical_hash(payload["cell"]),
            payload["purpose"])


def _token_valid(token):
    if token["token_kind"] == "NUMERIC_EXACT":
        return token["value_decimal"] is not None and token["raw_lexeme"] == token["value_decimal"]
    return token["value_decimal"] is token["raw_lexeme"] is None


class _RoleSourceResolver:
    """Private ephemeral semantic reader of *one* verified role prefix.

    Index/header, actor, clock, permit and payload shape checks have already
    passed the same Stage1A preflight. No combined role packet, raw I/O,
    actual issue/score calculation, or user-supplied verified context.
    """
    def __init__(self, ctx, verified):
        self.receipt,self.a,self.reg,self.g,self.policy,self.packet,self.trust,self.cells,opened,seen=verified
        self.authority_sha=ctx.expected_root_sha
        self.purpose=self.receipt.purpose
        self.scopes=_by(self.g["report_scopes"],"report_key_id")
        self.registry=_by(self.reg["entries"],"series_id")
        self.report_ids=sorted({x["report_key_id"] for x in self.cells.values()})
        self.opened=opened;self.seen=seen
        self.open_events=sorted(opened.values(),key=lambda e:e["header"]["event_seq"])
        self.permits=_by(self.trust["object_permits"],"object_id")
        self.discovery={}
        self.captures={}
        self.opaque_unknown={}
        self.opaque_semantic={}
        self.snapshots={}
        self.meta_reviews={}
        self.meta_matches={}
        self.cell_reviews={}
        self.cell_matches={}
        self.proofs={}
        self.resolutions=[]
        self.invalid_resolution={}
        self.tokens={}
        self.source_issues={}
        self.cell_issues={}
        self.admissions=[]
        self.graph_cache={}
        self._collect()

    def _seq(self, eid):
        return self.seen[eid]["header"]["event_seq"]

    def _source_issue(self, rk, sha, seq):
        self.source_issues.setdefault((rk,sha),[]).append(seq)

    def _cell_issue(self, sha, cid, seq):
        self.cell_issues.setdefault((sha,cid),[]).append(seq)

    def _capture_core(self, candidate, sha, seq):
        return [r for r in self.captures.get(candidate,[]) if r[0] <= seq and r[1]["content_sha"]==sha]

    def _candidate_digests(self,candidate,seq):
        return {r["content_sha"] for s,r,_ in self.captures.get(candidate,[]) if s<=seq}

    def _capture_source_eligible(self,eid,r):
        # Uncertainty spanning the printed-day start or possible pre-capture
        # observation remains evidence, not a positive role source. The stricter
        # semantic gate never changes Stage1A's envelope-only observation.
        return (r["complete_observation"]["lo"]>=50*self.scopes[r["report_key_id"]]["key"]["printed_day"]
                and r["complete_observation"]["lo"]>=self.seen[eid]["header"]["times"]["start"]["hi"])

    def _candidate_known(self,candidate,seq):
        entry=self.discovery[candidate]
        seen=self._candidate_digests(candidate,seq)
        if entry["payload"]["known_content_sha"] is not None:
            seen.add(entry["payload"]["known_content_sha"])
        return seen

    def _metadata_expected(self, p):
        scope=self.scopes[p["report_key_id"]]
        critical=("method","statistic_revision","currency","unit")
        return (p["source_scope_sha"]==canonical_hash(scope) and
                p["printed_day"]==scope["key"]["printed_day"] and
                all(all(p[k]==self.registry[sid][k] for k in critical)
                    for sid in scope["expected_series_ids"]))

    def _collect_opaque(self, rb):
        # Follow dependency refs only, never the global previous-event chain.
        # Stage1A's exact closure requires every relevant discovery OPEN;
        # a well-formed opaque discovery root therefore lies outside this
        # role's expected report set. No opaque payload or numeric value is
        # available here, and a hash alone is not semantic evidence.
        discovery_by_event={e["event_id"]:cid for cid,e in self.discovery.items()}
        roots={}
        own_cell_tag={"FEATURE":"FEATURE","FIT_LABEL":"FIT","OUTCOME_LABEL":"OUTCOME"}[self.purpose]
        own_admission=self.purpose+"_ADMISSION"
        single={"CAPTURE_ATTEMPT":"REPORT_DISCOVERY","SNAPSHOT_HELD":"CAPTURE_ATTEMPT",
                "REPORT_META_REVIEW":"SNAPSHOT_HELD",
                "FEATURE_CELL_REVIEW":"REPORT_META_MATCH","FIT_CELL_REVIEW":"REPORT_META_MATCH",
                "OUTCOME_CELL_REVIEW":"REPORT_META_MATCH"}
        pair={"REPORT_META_MATCH":"REPORT_META_REVIEW","FEATURE_CELL_MATCH":"FEATURE_CELL_REVIEW",
              "FIT_CELL_MATCH":"FIT_CELL_REVIEW","OUTCOME_CELL_MATCH":"OUTCOME_CELL_REVIEW",
              "REPORT_RESOLUTION":"REPORT_PROOF_REVIEW"}
        admit={"FEATURE_ADMISSION":"FEATURE_CELL_MATCH","FIT_LABEL_ADMISSION":"FIT_CELL_MATCH",
               "OUTCOME_LABEL_ADMISSION":"OUTCOME_CELL_MATCH"}
        for eid,e in sorted(self.seen.items(),key=lambda item:item[1]["header"]["event_seq"]):
            h=e["header"];tag=h["event_type"];seq=h["event_seq"];deps=h["dependency_refs"]
            if tag=="REPORT_DISCOVERY":
                _need(not deps,"DEPENDENCY_INVALID")
                roots[eid]={eid}
            else:
                roots[eid]=set().union(*(roots[d["event_id"]] for d in deps))
            if e["projection"]!="OPAQUE":continue
            # Validate the visible typed edge shape even when the trusted
            # commitment is opaque. Missing discovery/ancestry is structural
            # unknown, not proof that a potentially relevant act is unrelated.
            types=[d["event_type"] for d in deps]
            if tag=="REPORT_DISCOVERY":
                continue
            elif tag in single:
                _need(types==[single[tag]],"DEPENDENCY_INVALID")
            elif tag in pair:
                _need(types==[pair[tag],pair[tag]],"DEPENDENCY_INVALID")
            elif tag in admit:
                _need(types.count(admit[tag])==1 and
                      all(t in (admit[tag],"REPORT_RESOLUTION") for t in types),"DEPENDENCY_INVALID")
            else:
                _need(tag=="REPORT_PROOF_REVIEW","SCHEMA_MISMATCH")
                direct_discoveries={d["event_id"] for d in deps if d["event_type"]=="REPORT_DISCOVERY"}
                _need(1<=len(direct_discoveries)<=2 and roots[eid]==direct_discoveries and
                      all(t in ("REPORT_DISCOVERY","SNAPSHOT_HELD","FEATURE_CELL_MATCH",
                                "FIT_CELL_MATCH","OUTCOME_CELL_MATCH") for t in types),"DEPENDENCY_INVALID")
            _need(bool(roots[eid]),"DEPENDENCY_INVALID")
            candidates={discovery_by_event[d] for d in roots[eid] if d in discovery_by_event}
            if tag=="CAPTURE_ATTEMPT":
                # Exact readback establishes only capture identity. Without
                # it the relevant candidate remains possibly competing.
                if eid not in rb:
                    for cid in candidates:self.opaque_unknown.setdefault(cid,[]).append(seq)
            elif (h["wire_role"]=="NONE" or tag in (own_cell_tag+"_CELL_REVIEW",
                    own_cell_tag+"_CELL_MATCH",own_admission)):
                # Metadata/graph and same-purpose semantic commitments may
                # change authority, a cell conflict, or earliest selection.
                # Header ancestry cannot identify a hidden cell or verdict,
                # so hold the associated whole expected report as-of seq.
                for cid in candidates:
                    rk=self.discovery[cid]["payload"]["report_key_id"]
                    self.opaque_semantic.setdefault(rk,[]).append(seq)

    def _collect(self):
        # Relevant discovery payloads are OPEN and exhaustive by Stage1A closure.
        for env in self.open_events:
            if env["header"]["event_type"]=="REPORT_DISCOVERY":
                self.discovery[env["payload"]["candidate_id"]]=env
        rb=_by(self.trust["object_readbacks"],"capture_event_id")
        for eid,r in rb.items():
            seq=self._seq(eid);d=self.discovery.get(r["candidate_id"])
            _need(d is not None and self._seq(d["event_id"])<seq and
                  d["payload"]["report_key_id"]==r["report_key_id"] and
                  {q["event_id"] for q in self.seen[eid]["header"]["dependency_refs"]}=={d["event_id"]},
                  "DEPENDENCY_INVALID")
            self.captures.setdefault(r["candidate_id"],[]).append((seq,r,eid))
        self._collect_opaque(rb)
        for env in self.open_events:
            h=env["header"];p=env["payload"];eid=env["event_id"];tag=h["event_type"];seq=h["event_seq"]
            if tag=="SNAPSHOT_HELD":
                # Stage1A already proves matching successful OPEN capture.
                capture=self.opened[p["capture_event_id"]]["payload"]
                readback=rb[p["capture_event_id"]]
                self.snapshots[eid]={"payload":p,"capture_upper":capture["complete_observation"]["hi"],
                                     "capture_source_ok":self._capture_source_eligible(p["capture_event_id"],readback)}
            elif tag=="REPORT_META_REVIEW":
                snap=self.snapshots[p["snapshot_event_id"]]["payload"]
                _need(_core(snap)==_core(p),"DEPENDENCY_INVALID")
                valid=(self.snapshots[p["snapshot_event_id"]]["capture_source_ok"] and self._metadata_expected(p))
                self.meta_reviews[eid]=(p,valid)
                if not valid or p["verdict"]!="ACCEPT":
                    self._source_issue(p["report_key_id"],p["content_sha"],seq)
            elif tag=="REPORT_META_MATCH":
                x,xok=self.meta_reviews[p["review_A"]];y,yok=self.meta_reviews[p["review_B"]]
                _need(_core(x)==_core(y)==_core(p),"DEPENDENCY_INVALID")
                valid=(xok and yok and x["verdict"]==y["verdict"]=="ACCEPT" and
                       x["snapshot_event_id"]==y["snapshot_event_id"] and
                       all(x[k]==y[k] for k in ("source_scope_sha","method","statistic_revision","currency","unit","printed_day")))
                claimed=(p["verdict"]=="MATCHED_HELD_NOT_ADMITTED")
                if not valid or claimed!=valid:
                    self._source_issue(p["report_key_id"],p["content_sha"],seq)
                self.meta_matches[eid]=(p,valid and claimed,x["snapshot_event_id"])
            elif tag.endswith("_CELL_REVIEW"):
                mp,mok,sp=self.meta_matches[p["meta_match_event_id"]]
                cell=p["cell"];cid=canonical_hash(cell);rk=cell["report_key_id"]
                snap=self.snapshots[sp]
                permit=self.permits.get(snap["payload"]["object_id"])
                _need(p["candidate_id"]==mp["candidate_id"] and p["content_sha"]==mp["content_sha"] and
                      rk==mp["report_key_id"],"DEPENDENCY_INVALID")
                valid=(mok and p["locator"]["cell_id"]==cid
                       and p["locator"]["content_sha"]==p["content_sha"] and permit is not None
                       and permit["scope_series_id"] in (None,cell["series_id"]) and
                       _token_valid(p["token"]))
                if valid:
                    self.tokens.setdefault((p["content_sha"],cid),[]).append((seq,canonical_hash(p["token"]),p["token"]["token_kind"]))
                else:self._cell_issue(p["content_sha"],cid,seq)
                self.cell_reviews[eid]=(p,valid,snap["capture_upper"])
            elif tag.endswith("_CELL_MATCH"):
                x,xok,xcap=self.cell_reviews[p["review_A"]];y,yok,ycap=self.cell_reviews[p["review_B"]]
                cid=canonical_hash(p["cell"])
                _need(_cell_core(x)==_cell_core(y)==_cell_core(p),"DEPENDENCY_INVALID")
                core=(x["meta_match_event_id"]==y["meta_match_event_id"] and x["locator"]==y["locator"])
                valid=(core and xok and yok and x["verdict"]==y["verdict"]=="ACCEPT" and x["token"]==y["token"])
                claimed=(p["verdict"]=="MATCHED_HELD_NOT_ADMITTED")
                if not core or not xok or not yok or claimed!=valid:
                    self._cell_issue(p["content_sha"],cid,seq)
                self.cell_matches[eid]=(p,valid and claimed,x["token"],min(xcap,ycap))
            elif tag=="REPORT_PROOF_REVIEW":
                assertion=p["assertion"]
                valid=self._assertion_valid(assertion,h,seq)
                self.proofs[eid]=(assertion,valid and p["verdict"]=="ACCEPT")
                if p["verdict"]=="ACCEPT" and not valid:
                    self.invalid_resolution.setdefault(assertion["report_key_id"],[]).append(seq)
            elif tag=="REPORT_RESOLUTION":
                x,xok=self.proofs[p["proof_A"]];y,yok=self.proofs[p["proof_B"]]
                ass=p["assertion"]
                if p["decision"]=="ACCEPTED":
                    if xok and yok and ass==x==y:
                        self.resolutions.append((seq,eid,ass))
                    else:self.invalid_resolution.setdefault(ass["report_key_id"],[]).append(seq)
            elif tag.endswith("_ADMISSION"):
                # Verify after collecting all evidence; bounded exact earlier seq
                # is checked when evaluating, current graph is re-resolved.
                self.admissions.append(env)

    def _assertion_valid(self, ass, header, seq):
        rk=ass["report_key_id"];kind=ass["assertion_kind"];scope=self.scopes[rk]
        expected=scope["expected_series_ids"]
        if ass["scope_series_ids"]!=expected:return False
        sides=[(ass["left_candidate_id"],ass["left_content_sha"])]
        if kind=="RESOLVED_NOT_SAME_LOGICAL_KEY":
            if ass["right_candidate_id"] is not None or ass["right_content_sha"] is not None or ass["equivalence_pairs"]:return False
        else:
            a,b=ass["left_content_sha"],ass["right_content_sha"]
            if (ass["right_candidate_id"] is None or ass["right_candidate_id"]==ass["left_candidate_id"]
                or a is None or b is None or a==b):return False
            sides.append((ass["right_candidate_id"],b))
        actual={x["event_id"] for x in header["dependency_refs"]};required=set()
        for candidate,sha in sides:
            discovery=self.discovery.get(candidate)
            if (discovery is None or discovery["payload"]["report_key_id"]!=rk or self._seq(discovery["event_id"])>=seq):
                return False
            required.add(discovery["event_id"])
            known=self._candidate_known(candidate,seq-1)
            if sha is None:
                if known:return False
            else:
                if known!={sha} or not self._capture_core(candidate,sha,seq-1):return False
                # Exactly one matching successful snapshot for each known side,
                # no arbitrary extra proof deps or digest-only substitute.
                refs=[x for x in actual if x in self.snapshots and
                      _core(self.snapshots[x]["payload"])==(candidate,sha,rk) and self._seq(x)<seq]
                if len(refs)!=1:return False
                required.add(refs[0])
        if kind=="REVIEWED_EQUIVALENT":
            expected_cells={canonical_hash({"report_key_id":rk,"series_id":sid,
                            "printed_day":scope["key"]["printed_day"]}) for sid in expected}
            pairs=ass["equivalence_pairs"]
            if {x["cell_id"] for x in pairs}!=expected_cells or len(pairs)!=len(expected_cells):
                return False
            for pair in pairs:
                left,right=pair["left_match_event_id"],pair["right_match_event_id"]
                if left not in self.cell_matches or right not in self.cell_matches or left==right:return False
                lx,lok,lt,_=self.cell_matches[left];rx,rok,rt,_=self.cell_matches[right]
                if not (lok and rok and lt==rt and
                        _cell_core(lx)==(sides[0][0],sides[0][1],pair["cell_id"],self.purpose) and
                        _cell_core(rx)==(sides[1][0],sides[1][1],pair["cell_id"],self.purpose) and
                        self._seq(left)<seq and self._seq(right)<seq):return False
                required.update((left,right))
        elif ass["equivalence_pairs"]:return False
        return required==actual

    def _token_conflict(self,sha,cid,cut):
        visible=[(token,kind) for seq,token,kind in self.tokens.get((sha,cid),[]) if seq<=cut]
        return len({token for token,_ in visible})>1 or any(kind=="CONFLICT" for _,kind in visible)

    def _graph(self,rk,cut):
        cached=self.graph_cache.get((rk,cut))
        if cached is not None:return cached
        known={cid:e for cid,e in self.discovery.items() if e["payload"]["report_key_id"]==rk and self._seq(e["event_id"])<=cut}
        resolutions=[(seq,eid,ass) for seq,eid,ass in self.resolutions if seq<=cut and ass["report_key_id"]==rk]
        scope_bad=any(seq<=cut for seq in self.invalid_resolution.get(rk,[]))
        unknown_opaque=any(seq<=cut for seq in self.opaque_semantic.get(rk,[]))
        conflict=False;digests={};captured={};excluded=set()
        for cid in known:
            ds=self._candidate_known(cid,cut);caps=self._candidate_digests(cid,cut)
            # Contradictory successful bytes for one candidate cannot be hidden
            # by a later exclusion or an unrelated equal-price sibling.
            if len(ds)>1:conflict=True
            digests[cid]=next(iter(ds)) if len(ds)==1 else None
            eligible=any(s<=cut and self._capture_source_eligible(e,r) for s,r,e in self.captures.get(cid,[]))
            captured[cid]=(len(ds)==len(caps)==1 and ds==caps and eligible and
                           not any(v<=cut for v in self.opaque_unknown.get(cid,[])))
        relation_ids=set();usable=[]
        for _,eid,ass in resolutions:
            key=ass["relation_id"];left=ass["left_candidate_id"];right=ass["right_candidate_id"]
            valid=(key not in relation_ids and left in known and digests[left]==ass["left_content_sha"] and
                   (right is None or (right in known and digests[right]==ass["right_content_sha"])))
            relation_ids.add(key)
            if not valid:
                scope_bad=True;continue
            if ass["assertion_kind"]=="RESOLVED_NOT_SAME_LOGICAL_KEY":
                if left in excluded or any(v<=cut for v in self.opaque_unknown.get(left,[])):scope_bad=True
                excluded.add(left)
            usable.append((eid,ass))
        active=[k for k in known if k not in excluded]
        unresolved=[k for k in active if not captured[k]]
        if unresolved and len(active)>1:conflict=True
        values=sorted({digests[k] for k in active if captured[k]})
        parent={v:v for v in values}
        def find(v):
            while parent[v]!=v:v=parent[v]
            return v
        # Equivalence is an accepted report-wide relation, never derived from
        # matching one price. A later same-content/cell contradiction invalidates
        # the corresponding full proof and holds the report.
        for eid,ass in usable:
            if ass["assertion_kind"]!="REVIEWED_EQUIVALENT":continue
            left,right=ass["left_candidate_id"],ass["right_candidate_id"]
            a,b=digests[left],digests[right]
            if (left in excluded or right in excluded or a not in parent or b not in parent):
                scope_bad=True;continue
            if any(self._token_conflict(a,p["cell_id"],cut) or self._token_conflict(b,p["cell_id"],cut)
                   for p in ass["equivalence_pairs"]):
                conflict=True;continue
            aa,bb=find(a),find(b)
            if aa!=bb:parent[max(aa,bb)]=min(aa,bb)
        groups={}
        for v in values:groups.setdefault(find(v),[]).append(v)
        classes=[];by_sha={}
        for members in groups.values():
            item=sorted(members);classid=canonical_hash(item)
            classes.append({"class_id":classid,"member_content_shas":item})
            for sha in item:by_sha[sha]=classid
        classes.sort(key=lambda x:x["class_id"]);class_ids={x["class_id"] for x in classes}
        edges={};incoming={k:0 for k in class_ids};outgoing={k:0 for k in class_ids};nextid={}
        for eid,ass in usable:
            if ass["assertion_kind"]!="AUTHORITY_CONFIRMED_SUPERSEDES":continue
            left,right=ass["left_candidate_id"],ass["right_candidate_id"]
            a,b=by_sha.get(digests[left]),by_sha.get(digests[right])
            if left in excluded or right in excluded or a is None or b is None:
                scope_bad=True;continue
            if a==b or (a,b) in edges:
                conflict=True;continue
            edges[(a,b)]={"predecessor_class_id":a,"successor_class_id":b,"resolution_event_id":eid}
            incoming[b]+=1;outgoing[a]+=1;nextid[a]=b
        maximal=None
        if classes:
            roots=[k for k in class_ids if incoming[k]==0]
            ends=[k for k in class_ids if outgoing[k]==0]
            if (len(roots)!=1 or len(ends)!=1 or any(v>1 for v in incoming.values()) or any(v>1 for v in outgoing.values())):
                conflict=True
            else:
                visited=set();node=roots[0]
                while node is not None and node not in visited:
                    visited.add(node);node=nextid.get(node)
                if node is not None or visited!=class_ids:conflict=True
                else:maximal=ends[0]
        if conflict:status="REPORT_HELD_CONFLICT"
        elif scope_bad:status="REPORT_HELD_SCOPE"
        elif unresolved or unknown_opaque:status="REPORT_HELD_UNKNOWN"
        elif not active:status="REPORT_EMPTY"
        elif maximal is not None:status="REPORT_RESOLVED"
        else:status="REPORT_HELD_UNKNOWN"
        graph={"schema":"FX-REPORT-GRAPH-1","report_key_id":rk,
               "candidates":[{"candidate_id":cid,"content_sha":digests[cid],"excluded":cid in excluded} for cid in sorted(known)],
               "accepted_resolution_event_ids":sorted(eid for eid,_ in usable),
               "classes":classes,"edges":[edges[k] for k in sorted(edges)],
               "maximal_class_id":maximal if status=="REPORT_RESOLVED" else None,"status":status}
        _shape("ReportGraphDigest",graph)
        self.graph_cache[(rk,cut)]=graph
        return graph

    @staticmethod
    def _maximal_members(graph):
        if graph["status"]!="REPORT_RESOLVED":return set()
        return set(next(x["member_content_shas"] for x in graph["classes"] if x["class_id"]==graph["maximal_class_id"]))

    def _eligible_admissions(self):
        rows={}
        for env in self.admissions:
            p=env["payload"];h=env["header"];seq=h["event_seq"];eid=env["event_id"]
            cell=p["cell"];cid=canonical_hash(cell);rk=cell["report_key_id"]
            _need(p["authority_sha"]==self.authority_sha,"AUTHORITY_MISMATCH")
            mp,mok,tok,capture=self.cell_matches[p["match_event_id"]]
            _need(_cell_core(mp)==_cell_core(p),"DEPENDENCY_INVALID")
            if p["decision"]=="HELD":continue
            graph=self._graph(rk,seq-1)
            # Graph evidence at admission must already be available; internal
            # event ordering is not permission to incorporate later source acts.
            # Dependency seal chronology of exact match/resolution refs was
            # validated by preflight. Unreferenced prior candidate/calculation
            # with overlapping seal cannot establish a usable admission.
            graph_prior=[v for v in self.discovery.values()
                         if v["payload"]["report_key_id"]==rk and self._seq(v["event_id"])<seq]
            graph_prior_ids={v["event_id"] for v in graph_prior}
            for candidate in (v["payload"]["candidate_id"] for v in graph_prior):
                graph_prior_ids.update(e for s,_,e in self.captures.get(candidate,[]) if s<seq)
            graph_prior_ids.update(graph["accepted_resolution_event_ids"])
            direct={v["event_id"] for v in h["dependency_refs"]}
            before=(all(self.seen[e]["header"]["times"]["seal"]["hi"]<h["times"]["start"]["lo"] or
                        (e in direct and self.seen[e]["header"]["times"]["seal"]["hi"]==h["times"]["start"]["lo"])
                        for e in graph_prior_ids))
            acceptable=(mok and _cell_core(mp)==_cell_core(p) and
                        tok["token_kind"]=="NUMERIC_EXACT" and
                        graph["status"]=="REPORT_RESOLVED" and before and
                        p["content_sha"] in self._maximal_members(graph) and
                        not any(x["candidate_id"]==p["candidate_id"] and x["excluded"] for x in graph["candidates"]) and
                        p["applicable_resolution_event_ids"]==graph["accepted_resolution_event_ids"] and
                        not self._token_conflict(p["content_sha"],cid,seq-1))
            if acceptable:
                rows.setdefault(cid,[]).append((capture,p["content_sha"],p["candidate_id"],eid,tok["value_decimal"]))
            else:self._cell_issue(p["content_sha"],cid,seq)
        return rows

    def _role_rows(self,admissions,final_graphs,cut):
        rows=[]
        for cid,cell in sorted(self.cells.items(),key=lambda x:(x[1]["series_id"],x[1]["printed_day"])):
            rk=cell["report_key_id"];graph=final_graphs[rk];members=self._maximal_members(graph)
            excluded={x["candidate_id"] for x in graph["candidates"] if x["excluded"]}
            status="HELD_UNKNOWN_COVERAGE";value=source=candidate=admission=None
            if graph["status"]=="REPORT_HELD_CONFLICT":
                status="HELD_CONFLICT"
            elif graph["status"]=="REPORT_HELD_SCOPE":
                status="HELD_SOURCE_OR_IDENTITY"
            elif graph["status"]=="REPORT_EMPTY":
                status="NO_OBSERVATION_IN_COMPLETE_SCOPE"
            elif graph["status"]=="REPORT_RESOLVED":
                matching=[(p,ok,tok,cap) for p,ok,tok,cap in self.cell_matches.values()
                          if p["content_sha"] in members and p["candidate_id"] not in excluded and canonical_hash(p["cell"])==cid]
                positive=[x for x in admissions.get(cid,[]) if x[1] in members and x[2] not in excluded]
                if (any(self._token_conflict(sha,cid,cut) for sha in members) or
                        any(ok and tok["token_kind"]=="CONFLICT" for _,ok,tok,_ in matching)):
                    status="HELD_CONFLICT"
                elif (any(self.source_issues.get((rk,sha)) or self.cell_issues.get((sha,cid)) for sha in members)):
                    status="HELD_SOURCE_OR_IDENTITY"
                elif positive:
                    # Only independently admitted cells from maximal class;
                    # deterministic earliest eligible capture upper, then exact
                    # SHA, candidate and event tie. Never use favorable value.
                    _,source,candidate,admission,value=min(positive,key=lambda x:x[:4])
                    status="OBSERVED_ELIGIBLE"
                elif any(ok and tok["token_kind"]=="NUMERIC_EXACT" for _,ok,tok,_ in matching):
                    status="LATE_OR_NOT_ADMITTED"
                elif any(ok and tok["token_kind"] in ("EXPLICIT_NOT_AVAILABLE","NOT_LISTED") for _,ok,tok,_ in matching):
                    status="NO_OBSERVATION_IN_COMPLETE_SCOPE"
            common={"cell":cell,"status":status,"is_observed":value is not None,"source_sha":source,
                    "candidate_id":candidate,"admission_id":admission,"report_resolution_sha":canonical_hash(graph)}
            if self.purpose=="FEATURE":
                common.update({"value_kind":"OBSERVED" if value is not None else "UNAVAILABLE",
                               "value_decimal":value,"observed_price_decimal":value})
            else:common["actual_decimal"]=value
            rows.append(common)
        return rows

    def result(self, raw_packet):
        cut=self.receipt.event_count
        admissions=self._eligible_admissions()
        graphs={rk:self._graph(rk,cut) for rk in self.report_ids}
        rows=self._role_rows(admissions,graphs,cut)
        view_type,view_schema={"FEATURE":("FeatureView","FX-FEATURE-VIEW-1"),
                               "FIT_LABEL":("FitLabelView","FX-FIT-LABEL-VIEW-1"),
                               "OUTCOME_LABEL":("OutcomeLabelView","FX-OUTCOME-LABEL-VIEW-1")}[self.purpose]
        view={"schema":view_schema,"study_id":self.a["study_id"],"purpose":self.purpose,
              "phase_id":self.packet["phase_id"],"scope_id":self.receipt.scope_id,
              "C":self.trust["cutoff_C"],"authority_sha":self.authority_sha,
              "registry_sha":self.a["registry_sha"],"grid_sha":self.a["grid_sha"],
              "precommit_sha":self.a["precommit_sha"],"prefix_digest":self.receipt.prefix_digest,"rows":rows}
        _need(len(rows)==len(self.cells),"GRID_INTEGRITY_HOLD")
        _shape(view_type,view)
        bounds={"byte_limit":self.policy["max_canonical_bytes"],"node_limit":self.policy["max_nodes"],
                "depth_limit":self.policy["max_json_depth"]}
        vb=canonical_bytes(view,**bounds)
        custody={"schema":"FX-VIEW-CUSTODY-1","namespace":_FX_ONLY,"prefix_digest":self.receipt.prefix_digest,
                 "raw_packet_sha":self.receipt.packet_sha256,"raw_packet_bytes":len(raw_packet),"view_sha":_digest(vb)}
        _shape("ViewCustodyReceipt",custody)
        return FictionalRoleSourceView(self.purpose,vb,canonical_bytes(custody,**bounds),
                                      canonical_bytes([graphs[k] for k in sorted(graphs)],**bounds))


def _build_role_source_view(context, expected_trust_sha, trust_bytes, packet_bytes, purpose, packet_type):
    verified=_preflight(context,expected_trust_sha,trust_bytes,packet_bytes,purpose,packet_type,_return_verified=True)
    return _RoleSourceResolver(context,verified).result(packet_bytes)


def build_feature_source_view(context, expected_trust_sha, trust_bytes, feature_packet_bytes):
    """Fictional strict causal feature history only; never label plaintext."""
    return _build_role_source_view(context,expected_trust_sha,trust_bytes,feature_packet_bytes,"FEATURE","FeaturePacket")


def build_fit_label_source_view(context, expected_trust_sha, trust_bytes, fit_packet_bytes):
    """Fictional separately permitted historical target observations only."""
    return _build_role_source_view(context,expected_trust_sha,trust_bytes,fit_packet_bytes,"FIT_LABEL","FitLabelPacket")


def build_outcome_label_source_view(context, expected_trust_sha, trust_bytes, outcome_packet_bytes):
    """Fictional separately frozen source labels only. Actual-issue K and
    terminal score eligibility are NOT established by this source view."""
    return _build_role_source_view(context,expected_trust_sha,trust_bytes,outcome_packet_bytes,"OUTCOME_LABEL","OutcomeLabelPacket")

@dataclass(frozen=True)
class FictionalIssueCommitments:
    """Only a successful closed fictional issue check, never a live receipt.

    Consumers must reverify independent trust and prior evidence, not treat a
    Python instance (including a caller-constructed one) as authority.
    """
    authority_sha: str
    issue_trust_sha: str
    issue_trust_bytes: bytes
    issue_ledger_bytes: bytes
    status: str = "FICTIONAL_ISSUE_COMMITMENTS_ONLY"


def _issue_exact_set(actual, expected, reason="ALLOWLIST_MISMATCH"):
    _need(set(actual) == set(expected) and len(actual) == len(set(actual)), reason)


def _issue_prior_evidence(context, policy, bindings, records, purpose):
    """Recompute prior independently pinned role results; no result-token trust.

    Each record is the exact in-process tuple (external prefix trust SHA, trust
    bytes, role packet bytes, prior canonical view bytes, prior custody bytes).
    This is a function argument convention, not an additional wire record.
    """
    _need(type(records) is tuple and len(records) == len(bindings), "ALLOWLIST_MISMATCH")
    result = {}
    view_type, builder = {
        "FEATURE": ("FeatureView", build_feature_source_view),
        "FIT_LABEL": ("FitLabelView", build_fit_label_source_view),
    }[purpose]
    for entry in records:
        _need(type(entry) is tuple and len(entry) == 5)
        pin, trust_raw, packet_raw, view_raw, custody_raw = entry
        _hash(pin)
        _need(all(type(x) is bytes for x in entry[1:]))
        _need(0 < len(packet_raw) <= _LIMITS["input_utf8_bytes"], "RESOURCE_LIMIT")
        view = _load_shape(view_raw, view_type, policy)
        _need(view_raw == canonical_bytes(view), "HASH_MISMATCH")
        h = _digest(view_raw)
        _need(h in bindings and h not in result, "ALLOWLIST_MISMATCH")
        b = bindings[h]
        custody = _load_shape(custody_raw, "ViewCustodyReceipt", policy)
        _need(custody_raw == canonical_bytes(custody) and custody["view_sha"] == h and
              custody["prefix_digest"] == view["prefix_digest"] == b["prefix_digest"] and
              custody["raw_packet_sha"] == _digest(packet_raw) and
              custody["raw_packet_bytes"] == len(packet_raw), "HASH_MISMATCH")
        _need(view["purpose"] == b["purpose"] == purpose and
              view["scope_id"] == b["scope_id"] and view["C"] == b["C"],
              "ROLE_ACCESS_DENIED")
        rebuilt = builder(context, pin, trust_raw, packet_raw)
        _need(rebuilt.view_bytes == view_raw and rebuilt.custody_bytes == custody_raw,
              "HASH_MISMATCH")
        result[h] = view
    _issue_exact_set(result, bindings)
    return result


def _issue_prior_knowledge(context, policy, expected, records):
    """Replay only price-free PRE registers, never a caller's claimed decision."""
    _need(type(records) is tuple and len(records) == len(expected), "ALLOWLIST_MISMATCH")
    result = {}
    for entry in records:
        _need(type(entry) is tuple and len(entry) == 4)
        pin, trust_raw, register_raw, manifest_raw = entry
        _hash(pin)
        _need(all(type(x) is bytes for x in entry[1:]))
        manifest = _load_shape(manifest_raw, "KnowledgeDecisionManifest", policy)
        _need(manifest_raw == canonical_bytes(manifest), "HASH_MISMATCH")
        h = _digest(manifest_raw)
        _need(h in expected and h not in result, "ALLOWLIST_MISMATCH")
        _need(check_preissue_knowledge(context, pin, trust_raw, register_raw) == manifest_raw,
              "HASH_MISMATCH")
        result[h] = manifest
    _issue_exact_set(result, expected)
    return result


def _issue_path(key, row, origin):
    days = [p["day"] for p in row["prediction_path"]]
    required = key["window"]["days"]
    optional_inclusive = (key["horizon"] == "FX_MONTHLY_D0_D29" and
                          days == required + [origin["origin_day"] + 30])
    _need(days == required or optional_inclusive, "GRID_INTEGRITY_HOLD")
    # Catalog independently rejects non-model kinds and invalid decimals.
    _need(row["prediction_path_sha"] == canonical_hash(row["prediction_path"]), "HASH_MISMATCH")


def _issue_occurrence_order(o, occ, feature, fit, km, cert, closure, policy, orders, used):
    """Named, effective anchored dependency edges; strict external K proof edges."""
    def edge(pred, left, succ, right, *, strict=False):
        hi, lo = left["hi"], right["lo"]
        if hi < lo:
            return
        _need(not strict and hi == lo, "CHRONOLOGY_INVALID")
        token = (occ["occurrence_id"], pred, succ)
        proof = orders.get(token)
        _need(proof is not None and proof["same_tick"] == hi and token not in used,
              "CHRONOLOGY_INVALID")
        used.add(token)

    def internal(seal, anchor):
        _interval(seal, policy)
        _interval(anchor, policy)
        _need(seal["hi"] <= anchor["lo"], "CHRONOLOGY_INVALID")

    for k in ("source_view_seal", "source_view_anchor", "model_seal", "model_anchor",
              "output_seal", "output_anchor", "issue_operation_start", "actual_issue",
              "issue_complete", "terminal_seal", "terminal_anchor"):
        _interval(occ[k], policy)
    if fit is not None:
        _need(occ["fit_view_seal"] is not None and occ["fit_view_anchor"] is not None)
        internal(occ["fit_view_seal"], occ["fit_view_anchor"])
        _need(occ["fit_view_seal"] == fit["seal"] and
              occ["fit_view_anchor"] == fit["anchor_observed"] and
              o["F"] <= occ["fit_view_seal"]["lo"], "CHRONOLOGY_INVALID")
        edge("FIT_VIEW", occ["fit_view_anchor"], "MODEL", occ["model_seal"])
    else:
        _need(occ["fit_view_seal"] is None and occ["fit_view_anchor"] is None,
              "ROLE_ACCESS_DENIED")
    for seal, anchor in (("source_view_seal", "source_view_anchor"), ("model_seal", "model_anchor"),
                         ("output_seal", "output_anchor"), ("terminal_seal", "terminal_anchor")):
        internal(occ[seal], occ[anchor])
    _need(occ["source_view_seal"] == feature["seal"] and
          occ["source_view_anchor"] == feature["anchor_observed"] and
          o["O"] <= occ["source_view_seal"]["lo"], "CHRONOLOGY_INVALID")
    edge("FEATURE_VIEW", occ["source_view_anchor"], "MODEL", occ["model_seal"])
    edge("MODEL", occ["model_anchor"], "OUTPUT", occ["output_seal"])
    edge("KNOWLEDGE", km["gate_anchor"], "OUTPUT", occ["output_seal"], strict=True)
    edge("OUTPUT", occ["output_anchor"], "ISSUE_START", occ["issue_operation_start"])
    edge("ISSUE_START", occ["issue_operation_start"], "ISSUE_OCCURRENCE", occ["actual_issue"])
    edge("ISSUE_OCCURRENCE", occ["actual_issue"], "ISSUE_COMPLETE", occ["issue_complete"])
    edge("ISSUE_COMPLETE", occ["issue_complete"], "TERMINAL_SEAL", occ["terminal_seal"])
    _need(o["O"] <= occ["actual_issue"]["lo"] and
          occ["actual_issue"]["hi"] <= o["D"] and occ["terminal_seal"]["hi"] <= o["D"] and
          occ["terminal_anchor"]["hi"] < closure["deadline_proof"]["lo"], "CHRONOLOGY_INVALID")
    for k in ("planned_issuance_window", "actual_issue", "observed_through",
              "certificate_seal", "certificate_anchor"):
        _interval(cert[k], policy)
    w = km["planned_issuance_window"]
    _need(cert["planned_issuance_window"] == w and cert["actual_issue"] == occ["actual_issue"] and
          w["lo"] <= occ["actual_issue"]["lo"] <= occ["actual_issue"]["hi"] <= w["hi"],
          "CHRONOLOGY_INVALID")
    _need(occ["actual_issue"]["hi"] < cert["observed_through"]["lo"] and
          cert["observed_through"]["hi"] < cert["certificate_seal"]["lo"] and
          cert["certificate_seal"]["hi"] < cert["certificate_anchor"]["lo"] and
          cert["certificate_anchor"]["hi"] < occ["terminal_seal"]["lo"], "CHRONOLOGY_INVALID")


def validate_fictional_issues(context, expected_issue_trust_sha, issue_trust_bytes,
                              issue_ledger_bytes, allowed_feature_views_and_receipts,
                              allowed_fit_views_and_receipts, K_manifests):
    """API4 only. Independently pinned closed FIXTURE issue ledger or ReceiptHold.

    The two role collections contain prior exact (pin, trust, packet, view,
    custody) tuples. K_manifests holds (pin, trust, register, manifest) tuples.
    All are bounded tuples of bytes plus an external digest, not new wire types.
    Replaying the pure role and PRE-K validators protects against fabricated
    Python view/decision objects. No OUTCOME role, model execution or scoring.
    """
    a, reg, g, policy, pre = _context(context)
    _hash(expected_issue_trust_sha)
    trust = _load_shape(issue_trust_bytes, "IssueTrust", policy)
    _need(canonical_hash(trust) == expected_issue_trust_sha, "AUTHORITY_MISMATCH")
    grants = {r["actor_id"]:r["actor_role"] for r in a["actor_grants"]}
    _need(trust["authority_sha"] == context.expected_root_sha and
          trust["grid_sha"] == a["grid_sha"] and
          grants.get(trust["verifier_actor_id"]) == "ISSUE_VERIFIER", "AUTHORITY_MISMATCH")
    ledger = _load_shape(issue_ledger_bytes, "IssueLedger", policy)
    _need(trust["issue_ledger_sha"] == canonical_hash(ledger), "HASH_MISMATCH")
    _need(ledger["study_id"] == a["study_id"] and ledger["authority_sha"] == context.expected_root_sha and
          ledger["grid_sha"] == a["grid_sha"], "AUTHORITY_MISMATCH")
    origins, keys = _by(g["origins"], "origin_id"), _by(g["keys"], "key_id")
    closures, rows = _by(ledger["origins"], "origin_id"), _by(ledger["forecast_rows"], "key_id")
    _issue_exact_set(closures, origins, "GRID_INTEGRITY_HOLD")
    _issue_exact_set(rows, keys, "GRID_INTEGRITY_HOLD")
    _issue_exact_set(trust["verified_origin_ids"], origins, "GRID_INTEGRITY_HOLD")
    _issue_exact_set(trust["verified_terminal_closure_ids"], [c["closure_id"] for c in closures.values()])
    _need(len({c["closure_id"] for c in closures.values()}) == len(closures), "GRID_INTEGRITY_HOLD")

    issued = {}
    for oid, c in closures.items():
        _interval(c["deadline_proof"], policy)
        _need(grants.get(c["verifier_actor_id"]) == "TERMINAL_VERIFIER", "AUTHORITY_MISMATCH")
        _need(origins[oid]["D"] < c["deadline_proof"]["lo"], "CHRONOLOGY_INVALID")
        occ = c["occurrence"]
        _need(c["verified_no_eligible_issue"] is (occ is None), "GRID_INTEGRITY_HOLD")
        if occ is not None:
            _need(occ["origin_id"] == oid and occ["authority_sha"] == context.expected_root_sha and
                  occ["grid_sha"] == a["grid_sha"], "AUTHORITY_MISMATCH")
            issued[oid] = occ
    occurrence_ids = [v["occurrence_id"] for v in issued.values()]
    _need(len(set(occurrence_ids)) == len(occurrence_ids), "GRID_INTEGRITY_HOLD")
    _issue_exact_set(trust["verified_occurrence_ids"], occurrence_ids)

    used_model_outputs, used_views, used_k = set(), set(), set()
    manifests = _by(trust["prediction_manifests"], "origin_id")
    certs = _by(trust["knowledge_certificates"], "occurrence_id")
    _issue_exact_set(manifests, issued)
    _issue_exact_set(certs, occurrence_ids)
    _need(len({c["certificate_id"] for c in certs.values()}) == len(certs) and
          len({c["actual_boundary_proof_id"] for c in certs.values()}) == len(certs),
          "GRID_INTEGRITY_HOLD")
    _issue_exact_set(trust["verified_knowledge_certificate_shas"],
                     {canonical_hash(c) for c in certs.values()})
    bound = _by(trust["bound_views"], "view_sha")
    orders = {(p["occurrence_id"],p["predecessor_stage"],p["successor_stage"]):p
              for p in trust["same_tick_orders"]}
    used_orders = set()
    issued_rows = {oid:[] for oid in origins}
    for kid, row in rows.items():
        key = keys[kid]["key"]
        oid = key["origin_id"]
        _need(row["key"] == key and row["origin_id"] == oid, "GRID_INTEGRITY_HOLD")
        _need(row["row_digest"] == canonical_hash({k:v for k,v in row.items()
                                                   if k != "row_digest"}), "HASH_MISMATCH")
        occ = issued.get(oid)
        pointers = ("input_view_sha", "fit_view_sha", "model_fixture_sha",
                    "knowledge_decisions_sha", "prediction_path_sha")
        if row["status"] != "FORECAST_ISSUED":
            _need(row["reason"] is not None and not row["prediction_path"] and
                  all(row[k] is None for k in pointers), "GRID_INTEGRITY_HOLD")
            _need(row["occurrence_id"] is None or (occ is not None and
                  row["occurrence_id"] == occ["occurrence_id"]), "GRID_INTEGRITY_HOLD")
            continue
        _need(occ is not None and row["reason"] is None and
              row["occurrence_id"] == occ["occurrence_id"], "GRID_INTEGRITY_HOLD")
        _need(all(row[k] == occ[k] for k in pointers[:-1]), "HASH_MISMATCH")
        _need(origins[oid]["D"] < key["window"]["onset"] and
              occ["actual_issue"]["hi"] < key["window"]["onset"] and
              occ["terminal_seal"]["hi"] < key["window"]["onset"], "CHRONOLOGY_INVALID")
        _issue_path(key, row, origins[oid])
        issued_rows[oid].append(row)
        used_model_outputs.update((row["model_fixture_sha"], row["prediction_path_sha"]))

    fit_scopes = _by(pre["fit_scopes"], "origin_id")
    for oid, occ in issued.items():
        o = origins[oid]
        _need(issued_rows[oid], "GRID_INTEGRITY_HOLD")
        _need((o["F"] is None) is (occ["fit_view_sha"] is None), "ROLE_ACCESS_DENIED")
        required_views = [(occ["input_view_sha"], "FEATURE", oid, o["O"])]
        if o["F"] is not None:
            required_views.append((occ["fit_view_sha"], "FIT_LABEL", fit_scopes[oid]["fit_scope_id"], o["F"]))
        for sha, purpose, scope, C in required_views:
            b = bound.get(sha)
            _need(b is not None, "ALLOWLIST_MISMATCH")
            _need((b["purpose"], b["scope_id"], b["C"]) == (purpose, scope, C), "ROLE_ACCESS_DENIED")
            used_views.add(sha)
        used_k.add(occ["knowledge_decisions_sha"])
        m = manifests[oid]
        expected_bindings = [{"key_id":r["key_id"], "row_digest":r["row_digest"]}
                             for r in issued_rows[oid]]
        _need(m["study_id"] == a["study_id"] and m["grid_sha"] == a["grid_sha"] and
              m["occurrence_id"] == occ["occurrence_id"] and
              m["issued_rows"] == expected_bindings and
              canonical_hash(m) == occ["prediction_manifest_sha"], "HASH_MISMATCH")

    _issue_exact_set(bound, used_views)
    _issue_exact_set(trust["verified_view_seal_shas"], {canonical_hash(b) for b in bound.values()})
    # Existing closed IssueTrust has a single model/output digest allowlist:
    # exact referenced model fixture and output-path hashes. Separately bound
    # PredictionManifest objects pin every frozen issued-row digest.
    _issue_exact_set(trust["verified_model_output_shas"], used_model_outputs)
    _issue_exact_set(trust["verified_knowledge_sha"], used_k)
    feature_rows = _issue_prior_evidence(context, policy,
          {s:b for s,b in bound.items() if b["purpose"] == "FEATURE"},
          allowed_feature_views_and_receipts, "FEATURE")
    fit_rows = _issue_prior_evidence(context, policy,
          {s:b for s,b in bound.items() if b["purpose"] == "FIT_LABEL"},
          allowed_fit_views_and_receipts, "FIT_LABEL")
    kms = _issue_prior_knowledge(context, policy, used_k, K_manifests)

    for oid, occ in issued.items():
        o = origins[oid]
        f = feature_rows[occ["input_view_sha"]]
        _need(f["authority_sha"] == context.expected_root_sha and f["grid_sha"] == a["grid_sha"] and
              f["study_id"] == a["study_id"] and f["precommit_sha"] == a["precommit_sha"] and
              f["registry_sha"] == a["registry_sha"], "AUTHORITY_MISMATCH")
        observed = {(r["cell"]["series_id"], r["cell"]["printed_day"]):r for r in f["rows"]}
        km = kms[occ["knowledge_decisions_sha"]]
        _need(km["study_id"] == a["study_id"] and km["origin_id"] == oid and
              [r["key_id"] for r in km["key_decisions"]] == o["expected_key_ids"], "GRID_INTEGRITY_HOLD")
        decisions = _by(km["key_decisions"], "key_id")
        for row in issued_rows[oid]:
            sid = row["key"]["series_id"]
            r = observed.get((sid, o["origin_day"]))
            _need(r is not None and r["cell"] == _cell_mapping(g["report_scopes"], sid, o["origin_day"]) and
                  r["status"] == "OBSERVED_ELIGIBLE" and r["is_observed"] is True and
                  r["value_kind"] == "OBSERVED" and r["value_decimal"] is not None and
                  r["value_decimal"] == r["observed_price_decimal"] and
                  all(r[k] is not None for k in ("source_sha", "candidate_id", "admission_id")),
                  "GRID_INTEGRITY_HOLD")
            _need(decisions[row["key_id"]]["decision"] == "CLEAR_BOUNDED" and
                  decisions[row["key_id"]]["reason"] is None, "GRID_INTEGRITY_HOLD")
        if occ["fit_view_sha"] is not None:
            fv = fit_rows[occ["fit_view_sha"]]
            _need(fv["authority_sha"] == context.expected_root_sha and fv["grid_sha"] == a["grid_sha"] and
                  fv["study_id"] == a["study_id"] and fv["precommit_sha"] == a["precommit_sha"] and
                  fv["registry_sha"] == a["registry_sha"] and
                  [r["cell"] for r in fv["rows"]] == fit_scopes[oid]["allowed_cells"], "ROLE_ACCESS_DENIED")
        cert = certs[occ["occurrence_id"]]
        _need(cert["authority_sha"] == context.expected_root_sha and cert["grid_sha"] == a["grid_sha"] and
              cert["origin_id"] == oid and cert["clock_id"] == a["clock_id"] and
              grants.get(cert["verifier_actor_id"]) == "KNOWLEDGE_VERIFIER", "AUTHORITY_MISMATCH")
        _need(cert["preissue_register_sha"] == km["register_sha"] and
              cert["preissue_trust_sha"] == km["trust_slice_sha"] and
              cert["preissue_decisions_sha"] == occ["knowledge_decisions_sha"] and
              cert["prediction_manifest_sha"] == occ["prediction_manifest_sha"] and
              canonical_hash(cert) == occ["knowledge_certificate_sha"], "HASH_MISMATCH")
        _issue_occurrence_order(o, occ, bound[occ["input_view_sha"]],
            bound.get(occ["fit_view_sha"]), km, cert, closures[oid], policy, orders, used_orders)

    _issue_exact_set(orders, used_orders, "CHRONOLOGY_INVALID")
    return FictionalIssueCommitments(context.expected_root_sha, expected_issue_trust_sha,
                                      canonical_bytes(trust), canonical_bytes(ledger))

def _freeze_original_commitments(context, a, g, policy, fr, original):
    """Reverify only price-free prior proof inputs, not a Python result token.

    Original tuple = (external IssueTrust pin, IssueTrust bytes, external PRE-K
    trust pin, PRE trust bytes, PRE register bytes, PRE decision manifest bytes).
    The exact previous issued-row digest is in the existing PredictionManifest,
    not the numerical issue ledger. API7 must additionally match the exact full
    independently validated API4 occurrence/row; this metadata check alone
    does not turn malformed or absent issuance into an authorized issue.
    """
    _need(type(original) is tuple and len(original) == 6)
    issue_pin, issue_raw, k_pin, k_trust_raw, k_register_raw, k_manifest_raw = original
    _hash(issue_pin)
    _hash(k_pin)
    _need(all(type(raw) is bytes for raw in (issue_raw, k_trust_raw, k_register_raw, k_manifest_raw)))
    it = _load_shape(issue_raw, "IssueTrust", policy)
    _need(canonical_hash(it) == issue_pin, "AUTHORITY_MISMATCH")
    grants = {r["actor_id"]:r["actor_role"] for r in a["actor_grants"]}
    _need(it["authority_sha"] == context.expected_root_sha and it["grid_sha"] == a["grid_sha"] and
          grants.get(it["verifier_actor_id"]) == "ISSUE_VERIFIER", "AUTHORITY_MISMATCH")
    origins, keys = _by(g["origins"], "origin_id"), _by(g["keys"], "key_id")
    _issue_exact_set(it["verified_origin_ids"], origins, "GRID_INTEGRITY_HOLD")
    key = keys.get(fr["key_id"])
    _need(key is not None, "GRID_INTEGRITY_HOLD")
    oid = key["key"]["origin_id"]
    o = origins[oid]
    _need(fr["study_id"] == a["study_id"] and fr["L"] == key["label_cutoff_L"], "ROLE_ACCESS_DENIED")
    certs = _by(it["knowledge_certificates"], "occurrence_id")
    man = _by(it["prediction_manifests"], "origin_id")
    _issue_exact_set(it["verified_occurrence_ids"], certs)
    _issue_exact_set(it["verified_knowledge_certificate_shas"], {canonical_hash(c) for c in certs.values()})
    _need(len({c["certificate_id"] for c in certs.values()}) == len(certs) and
          len({c["actual_boundary_proof_id"] for c in certs.values()}) == len(certs) and
          len({c["origin_id"] for c in certs.values()}) == len(certs), "GRID_INTEGRITY_HOLD")
    _issue_exact_set(man, {c["origin_id"] for c in certs.values()})
    _need(set(man) <= set(origins), "GRID_INTEGRITY_HOLD")
    _issue_exact_set(it["verified_knowledge_sha"], {c["preissue_decisions_sha"] for c in certs.values()})
    cert, m = certs.get(fr["occurrence_id"]), man.get(oid)
    _need(cert is not None and m is not None, "GRID_INTEGRITY_HOLD")
    _need(cert["origin_id"] == oid and cert["authority_sha"] == context.expected_root_sha and
          cert["grid_sha"] == a["grid_sha"] and cert["clock_id"] == a["clock_id"] and
          grants.get(cert["verifier_actor_id"]) == "KNOWLEDGE_VERIFIER", "AUTHORITY_MISMATCH")
    _need(m["study_id"] == a["study_id"] and m["grid_sha"] == a["grid_sha"] and
          m["occurrence_id"] == cert["occurrence_id"] and
          {r["key_id"] for r in m["issued_rows"]} <= set(o["expected_key_ids"]) and
          fr["key_id"] in {r["key_id"] for r in m["issued_rows"]}, "GRID_INTEGRITY_HOLD")
    _need(canonical_hash(m) == cert["prediction_manifest_sha"] and
          canonical_hash(cert) == fr["actual_knowledge_certificate_sha"], "HASH_MISMATCH")
    km = _load_shape(k_manifest_raw, "KnowledgeDecisionManifest", policy)
    kr = _load_shape(k_register_raw, "KnowledgeRegister", policy)
    kt = _load_shape(k_trust_raw, "KnowledgeTrust", policy)
    _need(k_manifest_raw == canonical_bytes(km) and
          check_preissue_knowledge(context, k_pin, k_trust_raw, k_register_raw) == k_manifest_raw,
          "HASH_MISMATCH")
    kh = _digest(k_manifest_raw)
    _need(kr["origin_id"] == km["origin_id"] == oid and kr["study_id"] == km["study_id"] == a["study_id"],
          "AUTHORITY_MISMATCH")
    _need(km["register_sha"] == cert["preissue_register_sha"] == fr["issued_register_sha"] and
          km["trust_slice_sha"] == cert["preissue_trust_sha"] == k_pin and
          kh == cert["preissue_decisions_sha"] == fr["issued_knowledge_decisions_sha"],
          "HASH_MISMATCH")
    kd = _by(km["key_decisions"], "key_id").get(fr["key_id"])
    _need(kd is not None and kd["decision"] == "CLEAR_BOUNDED" and kd["reason"] is None,
          "GRID_INTEGRITY_HOLD")
    for name in ("planned_issuance_window", "actual_issue", "observed_through",
                 "certificate_seal", "certificate_anchor"):
        _interval(cert[name], policy)
    w, I = cert["planned_issuance_window"], cert["actual_issue"]
    _interval(fr["issue_bracket"], policy)
    _need(w == km["planned_issuance_window"] and I == fr["issue_bracket"] and
          o["O"] <= w["lo"] <= I["lo"] <= I["hi"] <= w["hi"] <= o["D"] and
          o["D"] < key["key"]["window"]["onset"] and km["gate_anchor"]["hi"] < I["lo"],
          "CHRONOLOGY_INVALID")
    # These are necessary price-free certificate bounds. The exact terminal
    # seal/anchor and dependency proof remain independently checked by API4,
    # not inferred or manufactured from this no-gap certificate.
    _need(I["hi"] < cert["observed_through"]["lo"] and
          cert["observed_through"]["hi"] < cert["certificate_seal"]["lo"] and
          cert["certificate_seal"]["hi"] < cert["certificate_anchor"]["lo"] and
          cert["certificate_anchor"]["hi"] < o["D"], "CHRONOLOGY_INVALID")
    return key, I, kr, kt, kd


def _freeze_witness_state(w, p, I, L, a, grants, policy):
    core = {k:v for k,v in w.items() if k != "witness_proof_sha"}
    _shape("WitnessCore", core)
    _need(p["witness_id"] == w["witness_id"] and p["witness_event_id"] == w["witness_event_id"] and
          p["exact_witness_core_sha"] == canonical_hash(core) and
          canonical_hash(p) == w["witness_proof_sha"], "HASH_MISMATCH")
    _need(grants.get(p["verifier_actor_id"]) == "KNOWLEDGE_VERIFIER" and
          p["clock_id"] == a["clock_id"], "AUTHORITY_MISMATCH")
    for name in ("evidence_observation", "evidence_seal", "evidence_anchor"):
        _interval(p[name], policy)
    _need(p["evidence_observation"]["hi"] < p["evidence_seal"]["lo"] and
          p["evidence_seal"]["hi"] < p["evidence_anchor"]["lo"] and
          p["evidence_anchor"]["hi"] < L, "CHRONOLOGY_INVALID")
    av, ev = w["availability"], w["evidence"]
    if av is not None:
        _interval(av, policy)
    if ev == "EXACT_TRUSTED":
        _need(w["kind"] in ("RELEASED", "OBSERVED", "KNOWN") and av is not None)
        _need(av["hi"] < p["evidence_observation"]["lo"], "CHRONOLOGY_INVALID")
        if av["hi"] <= I["lo"]:
            return "KNOWN_TARGET_HELD"
        return "ISSUE_TIME_UNCERTAIN" if av["lo"] <= I["hi"] else "CLEAR_BOUNDED"
    if ev == "BOUNDED_POSSIBLE":
        _need(w["kind"] == "PLAUSIBLE_UNRESOLVED" and av is not None)
        return "CLEAR_BOUNDED" if av["lo"] > I["hi"] else "ISSUE_TIME_UNCERTAIN"
    _need(ev == "UNRESOLVED_POSSIBLE" and w["kind"] == "PLAUSIBLE_UNRESOLVED")
    return "ISSUE_TIME_UNCERTAIN"


def check_freeze_knowledge(context, expected_freeze_trust_sha, freeze_trust_bytes,
                           freeze_register_bytes, original_price_free_register_and_manifest):
    """API6 only: closed price-free later knowledge of one issued fictional key.

    Original evidence is exactly the in-process six-tuple documented in
    _freeze_original_commitments. No numerical role views, label ledger,
    prediction paths or model are passed to this API. A successful result is
    only the existing canonical FreezeKnowledgeDecision; it is not proof of a
    label value, actual issue, actual knowledge or score. A terminal consumer
    must additionally verify full API4 issue and API5 outcome independently.
    """
    a, reg, g, policy, pre = _context(context)
    _hash(expected_freeze_trust_sha)
    ft = _load_shape(freeze_trust_bytes, "FreezeKnowledgeTrust", policy)
    _need(canonical_hash(ft) == expected_freeze_trust_sha, "AUTHORITY_MISMATCH")
    fr = _load_shape(freeze_register_bytes, "FreezeKnowledgeRegister", policy)
    _need(ft["authority_sha"] == context.expected_root_sha, "AUTHORITY_MISMATCH")
    grants = {r["actor_id"]:r["actor_role"] for r in a["actor_grants"]}
    _need(grants.get(ft["verifier_actor_id"]) == "KNOWLEDGE_VERIFIER", "AUTHORITY_MISMATCH")
    _need(ft["register_sha"] == canonical_hash(fr), "HASH_MISMATCH")
    for field in ("key_id", "occurrence_id", "L", "issued_register_sha",
                  "issued_knowledge_decisions_sha", "actual_knowledge_certificate_sha"):
        _need(ft[field] == fr[field], "HASH_MISMATCH")
    key, I, kr, kt, kd = _freeze_original_commitments(context, a, g, policy, fr,
                                                      original_price_free_register_and_manifest)
    # Exact per-key component inventory independently derived from full G,
    # not selected from later numeric label rows or a reduced witness set.
    sid = key["key"]["series_id"]
    components = [{"series_id":sid, "day":day,
                   "report_key_id":_cell_mapping(g["report_scopes"], sid, day)["report_key_id"]}
                  for day in key["key"]["window"]["days"]]
    inventory = fr["inventory"]
    _need([r["component"] for r in inventory] == components and
          ft["inventory_sha"] == canonical_hash(inventory), "PREFIX_INCOMPLETE")
    witnesses, proofs = _by(fr["witnesses"], "witness_id"), _by(ft["witness_proofs"], "witness_id")
    _issue_exact_set(ft["all_witness_ids"], witnesses, "PREFIX_INCOMPLETE")
    _issue_exact_set(proofs, witnesses, "PREFIX_INCOMPLETE")
    _issue_exact_set(ft["witness_proof_shas"], {canonical_hash(v) for v in proofs.values()},
                     "PREFIX_INCOMPLETE")
    oldw, oldp = _by(kr["witnesses"], "witness_id"), _by(kt["witness_proofs"], "witness_id")
    # The verified original PRE manifest already enumerates relevant witness
    # IDs per key. Every original relevant full witness and exact proof must
    # remain unchanged. A later resolution, alias, or usable price is never a
    # reason to erase earlier price-free evidence.
    for wid in kd["witness_ids"]:
        _need(wid in witnesses and wid in proofs and witnesses[wid] == oldw[wid] and
              proofs[wid] == oldp[wid], "PREFIX_INCOMPLETE")
    # No recycling another original witness's stable identity into the
    # selected key. Unrelated earlier witnesses are not copied into its scope.
    for wid in (set(witnesses) & set(oldw)):
        _need(wid in kd["witness_ids"] and witnesses[wid] == oldw[wid] and
              proofs[wid] == oldp[wid], "ROLE_ACCESS_DENIED")
    seen, states = set(), {}
    for inv in inventory:
        comp = inv["component"]
        for channel, field in (("INPUT_DISCOVERY", "input_channel_witness_ids"),
                               ("OUTCOME_METADATA", "outcome_channel_witness_ids")):
            for wid in inv[field]:
                _need(wid in witnesses and wid not in seen, "PREFIX_INCOMPLETE")
                seen.add(wid)
                w, p = witnesses[wid], proofs[wid]
                _need(w["channel"] == channel and w["series_id"] == comp["series_id"] and
                      w["component_day"] == comp["day"] and
                      w["report_key_id"] == comp["report_key_id"], "ROLE_ACCESS_DENIED")
                states[wid] = _freeze_witness_state(w, p, I, fr["L"], a, grants, policy)
    _need(seen == set(witnesses), "PREFIX_INCOMPLETE")
    if "KNOWN_TARGET_HELD" in states.values():
        decision, reason = "KNOWN_TARGET_HELD", "KNOWN_TARGET"
    elif "ISSUE_TIME_UNCERTAIN" in states.values():
        decision, reason = "ISSUE_TIME_UNCERTAIN", "KNOWN_TARGET"
    else:
        decision, reason = "CLEAR_BOUNDED", None
    result = {"schema":"FX-FREEZE-KNOWLEDGE-DECISION-1.1", "study_id":a["study_id"],
              "key_id":fr["key_id"], "occurrence_id":fr["occurrence_id"], "L":fr["L"],
              "issued_register_sha":fr["issued_register_sha"], "freeze_register_sha":canonical_hash(fr),
              "trust_sha":expected_freeze_trust_sha, "decision":decision, "reason":reason,
              "witness_ids":sorted(witnesses),
              "issued_knowledge_decisions_sha":fr["issued_knowledge_decisions_sha"],
              "actual_knowledge_certificate_sha":fr["actual_knowledge_certificate_sha"]}
    _shape("FreezeKnowledgeDecision", result)
    return canonical_bytes(result, byte_limit=policy["max_canonical_bytes"],
                           node_limit=policy["max_nodes"], depth_limit=policy["max_json_depth"])

# Stage1D API7 — closed fictional terminal counts, independently accepted R1+R1.1.
# No new wire type. Prior API4/API5/API6 validators and source are unchanged.
def _terminal_policy_bytes(value, policy):
    return canonical_bytes(value, byte_limit=policy["max_canonical_bytes"],
                           depth_limit=policy["max_json_depth"], node_limit=policy["max_nodes"])


def _terminal_ledger_root(raw, name, policy):
    """Only raw/domain/root validity; never apply array sorting or row repair."""
    v = _parse(raw, depth_limit=policy["max_json_depth"], node_limit=policy["max_nodes"])
    _terminal_policy_bytes(v, policy)
    fields = _CATALOG["records"][name]["required_fields"]
    _need(type(v) is dict and set(v) == set(fields))
    for k, field in fields.items():
        if field.startswith("["):
            _, lo, hi, _ = field[1:-1].split(";")
            _need(type(v[k]) is list and int(lo) <= len(v[k]) <= int(hi))
        else:
            _shape(field, v[k])
    return v


def _terminal_safe_id(row, field, spec="Hash"):
    if type(row) is not dict or field not in row:
        return None
    v = row[field]
    try:
        _shape(spec, v)
    except ReceiptHold:
        return None
    return v


def _terminal_groups(rows, field, spec="Hash"):
    groups, order, bad = {}, [], False
    for row in rows:
        v = _terminal_safe_id(row, field, spec)
        if v is None:
            bad = True
        else:
            groups.setdefault(v, []).append(row)
            order.append(v)
    return groups, bad or order != sorted(order) or any(len(rs) != 1 for rs in groups.values())


def _terminal_evidence_groups(records, length, evidence_pos):
    """Index exact supplied byte identity, preserving duplicates; no object method access."""
    if type(records) is not tuple or len(records) > 128:
        return {}, True
    groups, bad = {}, False
    for entry in records:
        if type(entry) is not tuple or len(entry) != length or type(entry[evidence_pos]) is not bytes:
            bad = True
            continue
        raw = entry[evidence_pos]
        if not (0 < len(raw) <= _LIMITS["input_utf8_bytes"]):
            bad = True
            continue
        groups.setdefault(_digest(raw), []).append(entry)
    return groups, bad or any(len(v) != 1 for v in groups.values())


def _terminal_one(groups, key):
    found = groups.get(key, ())
    _need(len(found) == 1, "ALLOWLIST_MISMATCH")
    return found[0]


def _terminal_row_common(k, row, entry, name):
    _shape(name, row)
    _need(row["key_id"] == k and row["key"] == entry["key"], "GRID_INTEGRITY_HOLD")
    _need(row["row_digest"] == canonical_hash({a:b for a,b in row.items() if a != "row_digest"}),
          "HASH_MISMATCH")


def _terminal_forecast_row(k, row, entry, origin, occ, *, issued):
    _terminal_row_common(k, row, entry, "ForecastRow")
    key = entry["key"]
    _need(row["origin_id"] == key["origin_id"], "GRID_INTEGRITY_HOLD")
    ptr = ("input_view_sha", "fit_view_sha", "model_fixture_sha",
           "knowledge_decisions_sha", "prediction_path_sha")
    if not issued:
        _need(row["status"] != "FORECAST_ISSUED" and row["reason"] is not None and
              not row["prediction_path"] and all(row[p] is None for p in ptr), "GRID_INTEGRITY_HOLD")
        _need(row["occurrence_id"] is None or (occ is not None and
              row["occurrence_id"] == occ["occurrence_id"]), "GRID_INTEGRITY_HOLD")
        return
    _need(occ is not None and row["status"] == "FORECAST_ISSUED" and row["reason"] is None and
          row["occurrence_id"] == occ["occurrence_id"], "GRID_INTEGRITY_HOLD")
    _need(all(row[p] == occ[p] for p in ptr[:-1]), "HASH_MISMATCH")
    _need(origin["D"] < key["window"]["onset"] and occ["actual_issue"]["hi"] < key["window"]["onset"] and
          occ["terminal_seal"]["hi"] < key["window"]["onset"], "CHRONOLOGY_INVALID")
    _issue_path(key, row, origin)


def _terminal_replay_local_issue(context, a, g, pre, policy, trust, oid, o, closure, occ,
                                 claims, row_groups, keys, feature_groups, fit_groups, k_groups):
    """Independently reprove one complete occurrence against the ORIGINAL full trust.

    Local subset checks never run API4 against modified trust, context or grid.
    Global set integrity comes from the unchanged full API4 replay.
    """
    grants = {r["actor_id"]:r["actor_role"] for r in a["actor_grants"]}
    _need(occ["origin_id"] == oid and occ["authority_sha"] == context.expected_root_sha and
          occ["grid_sha"] == a["grid_sha"] and occ["occurrence_id"] in trust["verified_occurrence_ids"],
          "AUTHORITY_MISMATCH")
    manifests = _by(trust["prediction_manifests"], "origin_id")
    certs = _by(trust["knowledge_certificates"], "occurrence_id")
    m, cert = manifests.get(oid), certs.get(occ["occurrence_id"])
    _need(m is not None and cert is not None, "ALLOWLIST_MISMATCH")
    _need(len([c for c in certs.values() if c["origin_id"] == oid]) == 1 and
          len([x for x in manifests.values() if x["occurrence_id"] == occ["occurrence_id"]]) == 1,
          "GRID_INTEGRITY_HOLD")
    for field in ("certificate_id", "actual_boundary_proof_id"):
        _need(sum(c[field] == cert[field] for c in certs.values()) == 1, "GRID_INTEGRITY_HOLD")
    _need(canonical_hash(cert) == occ["knowledge_certificate_sha"] and
          occ["knowledge_certificate_sha"] in trust["verified_knowledge_certificate_shas"], "HASH_MISMATCH")
    _need(m["study_id"] == a["study_id"] and m["grid_sha"] == a["grid_sha"] and
          m["occurrence_id"] == occ["occurrence_id"] and canonical_hash(m) == occ["prediction_manifest_sha"],
          "HASH_MISMATCH")
    mids = {b["key_id"] for b in m["issued_rows"]}
    _need(mids and mids <= set(o["expected_key_ids"]), "GRID_INTEGRITY_HOLD")
    # An extra, duplicate, malformed, or mismatched signed issued row breaks
    # the whole output. A held sibling omitted from this exact manifest does not.
    _need(len(claims) == len(mids) and all(k in mids for k in claims) and set(claims) == mids,
          "GRID_INTEGRITY_HOLD")
    rows = {}
    for b in m["issued_rows"]:
        k = b["key_id"]
        row = _terminal_one(row_groups, k)
        _terminal_forecast_row(k, row, keys[k], o, occ, issued=True)
        _need(row["row_digest"] == b["row_digest"] and all(row[p] in trust["verified_model_output_shas"]
              for p in ("model_fixture_sha", "prediction_path_sha")), "HASH_MISMATCH")
        rows[k] = row
    _need((o["F"] is None) is (occ["fit_view_sha"] is None), "ROLE_ACCESS_DENIED")
    fit_scopes = _by(pre["fit_scopes"], "origin_id")
    bound = _by(trust["bound_views"], "view_sha")
    def role(sha, purpose, scope, cutoff, records):
        b = bound.get(sha)
        _need(b is not None and canonical_hash(b) in trust["verified_view_seal_shas"], "ALLOWLIST_MISMATCH")
        _need((b["purpose"],b["scope_id"],b["C"]) == (purpose,scope,cutoff), "ROLE_ACCESS_DENIED")
        v = _issue_prior_evidence(context, policy, {sha:b}, (_terminal_one(records,sha),), purpose)[sha]
        _need(v["authority_sha"] == context.expected_root_sha and v["grid_sha"] == a["grid_sha"] and
              v["study_id"] == a["study_id"] and v["precommit_sha"] == a["precommit_sha"] and
              v["registry_sha"] == a["registry_sha"], "AUTHORITY_MISMATCH")
        return v
    f = role(occ["input_view_sha"],"FEATURE",oid,o["O"],feature_groups)
    if o["F"] is not None:
        fv = role(occ["fit_view_sha"],"FIT_LABEL",fit_scopes[oid]["fit_scope_id"],o["F"],fit_groups)
        _need([r["cell"] for r in fv["rows"]] == fit_scopes[oid]["allowed_cells"], "ROLE_ACCESS_DENIED")
    kh = occ["knowledge_decisions_sha"]
    _need(kh in trust["verified_knowledge_sha"], "ALLOWLIST_MISMATCH")
    k_entry = _terminal_one(k_groups,kh)
    km = _issue_prior_knowledge(context,policy,{kh},(k_entry,))[kh]
    _need(km["study_id"] == a["study_id"] and km["origin_id"] == oid and
          [r["key_id"] for r in km["key_decisions"]] == o["expected_key_ids"], "GRID_INTEGRITY_HOLD")
    decisions = _by(km["key_decisions"],"key_id")
    observed = {(r["cell"]["series_id"],r["cell"]["printed_day"]):r for r in f["rows"]}
    for k,row in rows.items():
        sid = row["key"]["series_id"]
        r = observed.get((sid,o["origin_day"]))
        _need(r is not None and r["cell"] == _cell_mapping(g["report_scopes"],sid,o["origin_day"]) and
              r["status"] == "OBSERVED_ELIGIBLE" and r["is_observed"] is True and r["value_kind"] == "OBSERVED" and
              r["value_decimal"] is not None and r["value_decimal"] == r["observed_price_decimal"] and
              all(r[p] is not None for p in ("source_sha","candidate_id","admission_id")), "GRID_INTEGRITY_HOLD")
        _need(decisions[k]["decision"] == "CLEAR_BOUNDED" and decisions[k]["reason"] is None, "GRID_INTEGRITY_HOLD")
    _need(cert["authority_sha"] == context.expected_root_sha and cert["grid_sha"] == a["grid_sha"] and
          cert["origin_id"] == oid and cert["clock_id"] == a["clock_id"] and
          grants.get(cert["verifier_actor_id"]) == "KNOWLEDGE_VERIFIER", "AUTHORITY_MISMATCH")
    _need(cert["preissue_register_sha"] == km["register_sha"] and cert["preissue_trust_sha"] == km["trust_slice_sha"] and
          cert["preissue_decisions_sha"] == kh and cert["prediction_manifest_sha"] == occ["prediction_manifest_sha"],
          "HASH_MISMATCH")
    orders = {(p["occurrence_id"],p["predecessor_stage"],p["successor_stage"]):p
              for p in trust["same_tick_orders"] if p["occurrence_id"] == occ["occurrence_id"]}
    used = set()
    _issue_occurrence_order(o,occ,bound[occ["input_view_sha"]],bound.get(occ["fit_view_sha"]),km,cert,closure,policy,orders,used)
    _issue_exact_set(orders,used,"CHRONOLOGY_INVALID")
    return rows, (occ, cert, k_entry)


def _terminal_issue_projection(context, a, g, pre, policy, original):
    keys = _by(g["keys"],"key_id"); origins = _by(g["origins"],"origin_id"); allkeys = set(keys)
    # maps: valid terminal rows, independently proven issue metadata, proven absence.
    out, issued, never, invalid = {}, {}, set(), set()
    parsed, bad, duplicates, unexpected = False, True, set(), set()
    if type(original) is not tuple or len(original) != 6:
        return parsed,bad,out,issued,never,allkeys,duplicates,unexpected
    ipin,itraw,ilraw,features,fits,k_records = original
    try:
        ledger = _terminal_ledger_root(ilraw,"IssueLedger",policy)
        parsed = True
    except ReceiptHold:
        return parsed,bad,out,issued,never,allkeys,duplicates,unexpected
    row_groups, row_bad = _terminal_groups(ledger["forecast_rows"],"key_id")
    duplicates = {k for k,rs in row_groups.items() if len(rs)>1};unexpected=set(row_groups)-allkeys
    try:
        _hash(ipin);trust=_load_shape(itraw,"IssueTrust",policy)
        grants={r["actor_id"]:r["actor_role"] for r in a["actor_grants"]}
        _need(canonical_hash(trust)==ipin and trust["authority_sha"]==context.expected_root_sha and
              trust["grid_sha"]==a["grid_sha"] and grants.get(trust["verifier_actor_id"])=="ISSUE_VERIFIER", "AUTHORITY_MISMATCH")
        _need(trust["issue_ledger_sha"]==canonical_hash(ledger),"HASH_MISMATCH")
        _need(ledger["study_id"]==a["study_id"] and ledger["authority_sha"]==context.expected_root_sha and
              ledger["grid_sha"]==a["grid_sha"],"AUTHORITY_MISMATCH")
    except ReceiptHold:
        return parsed,bad,out,issued,never,allkeys,duplicates,unexpected
    # Full exact original API4 replay first. Its global HOLD is permanent in
    # this projection; no reduced/re-pinned context or altered trust follows.
    try:
        validate_fictional_issues(context,*original)
        full=True
    except ReceiptHold:
        full=False
    bad = not full or row_bad or bool(unexpected)
    kgroups,kbad=_terminal_evidence_groups(k_records,4,3)
    if full:
        closures=_by(ledger["origins"],"origin_id");certs=_by(trust["knowledge_certificates"],"occurrence_id")
        out=_by(ledger["forecast_rows"],"key_id")
        for k,row in out.items():
            if row["status"]=="FORECAST_ISSUED":
                occ=closures[row["origin_id"]]["occurrence"]
                issued[k]=(occ,certs[occ["occurrence_id"]],_terminal_one(kgroups,occ["knowledge_decisions_sha"]))
            else:never.add(k)
        return parsed,False,out,issued,never,invalid,duplicates,unexpected
    closure_groups,_=_terminal_groups(ledger["origins"],"origin_id","FxId")
    # Keep even safe IDs of malformed claims for collision analysis; invalid
    # claims cannot supply positive authority or a fabricated no-issue state.
    closeids,occids={},{}
    for c in ledger["origins"]:
        cid=_terminal_safe_id(c,"closure_id","FxId")
        if cid is not None:closeids[cid]=closeids.get(cid,0)+1
        if type(c) is dict:
            oi=_terminal_safe_id(c.get("occurrence"),"occurrence_id","FxId")
            if oi is not None:occids[oi]=occids.get(oi,0)+1
    fg,_=_terminal_evidence_groups(features,5,3);ftg,_=_terminal_evidence_groups(fits,5,3)
    for oid,o in origins.items():
        okeys=set(o["expected_key_ids"])
        try:
            closure=_terminal_one(closure_groups,oid)
            _shape("OriginTerminalClosure",closure);_interval(closure["deadline_proof"],policy)
            _need(oid in trust["verified_origin_ids"] and closure["closure_id"] in trust["verified_terminal_closure_ids"] and
                  closeids[closure["closure_id"]]==1 and grants.get(closure["verifier_actor_id"])=="TERMINAL_VERIFIER", "AUTHORITY_MISMATCH")
            _need(o["D"]<closure["deadline_proof"]["lo"],"CHRONOLOGY_INVALID")
            occ=closure["occurrence"]
            _need(closure["verified_no_eligible_issue"] is (occ is None),"GRID_INTEGRITY_HOLD")
            if occ is None:
                # Independently certified absence, not absence of a row.
                # A competing manifest/cert for this origin defeats absence.
                _need(not any(m["origin_id"]==oid for m in trust["prediction_manifests"]) and
                      not any(c["origin_id"]==oid for c in trust["knowledge_certificates"]),"GRID_INTEGRITY_HOLD")
                verified_rows={};never.update(okeys)
            else:
                _need(occids[occ["occurrence_id"]]==1,"GRID_INTEGRITY_HOLD")
                claims=[]
                for row in ledger["forecast_rows"]:
                    if type(row) is not dict or row.get("status")!="FORECAST_ISSUED":continue
                    kid=_terminal_safe_id(row,"key_id")
                    if kid in okeys or row.get("origin_id")==oid or row.get("occurrence_id")==occ["occurrence_id"]:
                        claims.append(kid)
                verified_rows,meta=_terminal_replay_local_issue(context,a,g,pre,policy,trust,oid,o,closure,occ,
                    claims,row_groups,keys,fg,ftg,kgroups)
                out.update(verified_rows);issued.update({k:meta for k in verified_rows});never.update(okeys-set(verified_rows))
        except ReceiptHold:
            invalid.update(okeys);continue
        for k in okeys-set(verified_rows):
            if k not in row_groups:continue
            try:
                row=_terminal_one(row_groups,k)
                _terminal_forecast_row(k,row,keys[k],o,occ,issued=False);out[k]=row
            except ReceiptHold:
                invalid.add(k)
    invalid.update((set(row_groups)&allkeys)-set(out))
    return parsed,bad,out,issued,never,invalid,duplicates,unexpected


def _terminal_outcome_scope(context,a,g,policy,proof,scope_entries,entry):
    """Original independent API5 evidence; full scope keys even missing terminals."""
    _need(type(entry) is tuple and len(entry)==5)
    pin,trust_raw,packet,view_raw,custody_raw=entry
    _hash(pin);_need(all(type(x) is bytes for x in entry[1:]))
    _need(0<len(packet)<=_LIMITS["input_utf8_bytes"],"RESOURCE_LIMIT")
    pt=_load_shape(trust_raw,"PrefixTrustSlice",policy)
    _need(canonical_hash(pt)==pin and pt["closure"]["boundary_evidence_id"]==proof["closure_evidence_id"],"HASH_MISMATCH")
    view=_load_shape(view_raw,"OutcomeLabelView",policy);custody=_load_shape(custody_raw,"ViewCustodyReceipt",policy)
    _need(view_raw==canonical_bytes(view) and custody_raw==canonical_bytes(custody),"HASH_MISMATCH")
    _need(_digest(view_raw)==proof["view_sha"]==custody["view_sha"] and
          view["prefix_digest"]==proof["prefix_digest"]==custody["prefix_digest"] and
          custody["raw_packet_sha"]==_digest(packet) and custody["raw_packet_bytes"]==len(packet),"HASH_MISMATCH")
    _need(view["scope_id"]==proof["label_scope_id"]==pt["scope_id"] and
          view["C"]==proof["L"]==pt["cutoff_C"] and pt["purpose"]=="OUTCOME_LABEL", "ROLE_ACCESS_DENIED")
    _need(view["authority_sha"]==context.expected_root_sha and view["grid_sha"]==a["grid_sha"] and
          view["study_id"]==a["study_id"] and view["registry_sha"]==a["registry_sha"] and
          view["precommit_sha"]==a["precommit_sha"],"AUTHORITY_MISMATCH")
    _need(proof["target_end_key_ids"]==sorted(k["key_id"] for k in scope_entries) and
          all(k["label_cutoff_L"]==proof["L"] and k["label_scope_id"]==proof["label_scope_id"] for k in scope_entries),
          "PREFIX_INCOMPLETE")
    rebuilt=build_outcome_label_source_view(context,pin,trust_raw,packet)
    _need(rebuilt.view_bytes==view_raw and rebuilt.custody_bytes==custody_raw,"HASH_MISMATCH")
    expected={}
    for k in scope_entries:
        for day in k["key"]["window"]["days"]:
            sid=k["key"]["series_id"];cell=_cell_mapping(g["report_scopes"],sid,day)
            expected[(sid,day)]=cell
    source={(v["cell"]["series_id"],v["cell"]["printed_day"]):v for v in view["rows"]}
    _need(set(source)==set(expected) and all(source[k]["cell"]==expected[k] for k in expected),"PREFIX_INCOMPLETE")
    return source


def _terminal_freeze_decision(context,a,policy,k,key,row,meta,original,entry):
    """API6 requires exact original six-field bytes, no reduced global trust."""
    _need(type(entry) is tuple and len(entry)==5)
    pin,tr,rg,prior,decision_raw=entry
    _hash(pin);_need(type(tr) is bytes and type(rg) is bytes and type(decision_raw) is bytes)
    _need(type(prior) is tuple and len(prior)==6 and type(prior[0]) is str and type(prior[2]) is str and
          all(type(prior[i]) is bytes for i in (1,3,4,5)))
    occ,cert,pre_entry=meta
    _need(prior==(original[0],original[1],*pre_entry),"HASH_MISMATCH")
    d=_load_shape(decision_raw,"FreezeKnowledgeDecision",policy)
    _need(decision_raw==canonical_bytes(d) and _digest(decision_raw)==row["knowledge_at_freeze_sha"],"HASH_MISMATCH")
    _need(check_freeze_knowledge(context,pin,tr,rg,prior)==decision_raw,"HASH_MISMATCH")
    _need(d["study_id"]==a["study_id"] and d["key_id"]==k and d["L"]==key["label_cutoff_L"] and
          d["occurrence_id"]==occ["occurrence_id"]==row["occurrence_id"] and
          d["issued_register_sha"]==cert["preissue_register_sha"] and
          d["issued_knowledge_decisions_sha"]==occ["knowledge_decisions_sha"] and
          d["actual_knowledge_certificate_sha"]==occ["knowledge_certificate_sha"]==canonical_hash(cert),"HASH_MISMATCH")
    return d


def _terminal_label_status(row, source_rows, issue_known, k_decision):
    """Exact first supported held representation. No numeric label or metric computation."""
    all_observed=all(r["status"]=="OBSERVED_ELIGIBLE" for r in source_rows)
    if row["status"]=="LABEL_ELIGIBLE":
        _need(row["reason"] is None and all_observed and
              (not issue_known or (k_decision is not None and k_decision["decision"]=="CLEAR_BOUNDED")),
              "GRID_INTEGRITY_HOLD")
        expected=[]
        for r in source_rows:
            cell=r["cell"]
            _need(r["is_observed"] is True and all(r[x] is not None for x in ("actual_decimal","source_sha","admission_id","candidate_id")),"GRID_INTEGRITY_HOLD")
            expected.append({"component":{"series_id":cell["series_id"],"day":cell["printed_day"],"report_key_id":cell["report_key_id"]},
                "cell_status":"OBSERVED_ELIGIBLE","source_sha":r["source_sha"],"admission_id":r["admission_id"],
                "observation_decimal":r["actual_decimal"],"label_view_sha":row["label_view_sha"]})
        _need(row["components"]==expected,"HASH_MISMATCH")
        return
    _need(row["reason"] is not None and row["components"]==[],"GRID_INTEGRITY_HOLD")
    pair=(row["status"],row["reason"])
    if k_decision is not None and k_decision["decision"]!="CLEAR_BOUNDED":
        _need(issue_known and k_decision["decision"] in ("KNOWN_TARGET_HELD","ISSUE_TIME_UNCERTAIN") and
              k_decision["reason"]=="KNOWN_TARGET" and pair==("LABEL_KNOWN_TARGET_HELD","KNOWN_TARGET"),"GRID_INTEGRITY_HOLD")
        return
    if all_observed:
        _need(issue_known and k_decision is None and row["knowledge_at_freeze_sha"] is None and
              pair==("LABEL_OTHER_HELD","INCOMPLETE_CLOSURE"),"GRID_INTEGRITY_HOLD")
        return
    table={"NO_OBSERVATION_IN_COMPLETE_SCOPE":{("LABEL_MISSING","MISSING")},
           "HELD_CONFLICT":{("LABEL_CONFLICT","CONFLICT")},
           "LATE_OR_NOT_ADMITTED":{("LABEL_LATE","LATE"),("LABEL_NOT_ADMITTED","NO_ADMISSION")},
           "HELD_SOURCE_OR_IDENTITY":set(),"HELD_UNKNOWN_COVERAGE":set()}
    choices={('LABEL_OTHER_HELD','OTHER_CONTROLLED')}
    for r in source_rows:
        if r["status"]!="OBSERVED_ELIGIBLE":choices.update(table[r["status"]])
    _need(pair in choices,"GRID_INTEGRITY_HOLD")


def _terminal_label_projection(context,a,g,policy,original,issued,never,expected_trust,trust_raw,ledger_raw,outcomes,freeze):
    keys=_by(g["keys"],"key_id");allkeys=set(keys);out={};invalid=set();parsed=False;bad=True
    duplicates,unexpected=set(),set()
    try:
        ledger=_terminal_ledger_root(ledger_raw,"LabelLedger",policy);parsed=True
    except ReceiptHold:
        return parsed,bad,out,allkeys,duplicates,unexpected
    groups,rowbad=_terminal_groups(ledger["labels"],"key_id")
    duplicates={k for k,rs in groups.items() if len(rs)>1};unexpected=set(groups)-allkeys
    try:
        _hash(expected_trust);t=_load_shape(trust_raw,"LabelTrust",policy)
        grants={r["actor_id"]:r["actor_role"] for r in a["actor_grants"]}
        _need(canonical_hash(t)==expected_trust and t["authority_sha"]==context.expected_root_sha and
              t["grid_sha"]==a["grid_sha"] and grants.get(t["verifier_actor_id"])=="TERMINAL_VERIFIER", "AUTHORITY_MISMATCH")
        _need(t["label_ledger_sha"]==canonical_hash(ledger),"HASH_MISMATCH")
        _need(ledger["study_id"]==a["study_id"] and ledger["authority_sha"]==context.expected_root_sha and
              ledger["grid_sha"]==a["grid_sha"],"AUTHORITY_MISMATCH")
    except ReceiptHold:
        return parsed,bad,out,allkeys,duplicates,unexpected
    # Scope evidence is selected by full original G, never by surviving rows.
    scopes={}
    for k in keys.values():scopes.setdefault(k["label_scope_id"],[]).append(k)
    proofs=_by(t["scope_proofs"],"label_scope_id")
    og,obad=_terminal_evidence_groups(outcomes,5,3);fg,fbad=_terminal_evidence_groups(freeze,5,4)
    # Exact global inventories: independently signed full expected scopes, view,
    # prefix, key/end closure and submitted receipt sets. A local missing scope
    # need not destroy disjoint proof-closed scopes, but global HOLD is fixed.
    required_f={v for r in ledger["labels"] if (v:=_terminal_safe_id(r,"knowledge_at_freeze_sha")) is not None}
    view_set={p["view_sha"] for p in proofs.values()};prefix_set={p["prefix_digest"] for p in proofs.values()}
    expected_end={k for p in proofs.values() for k in p["target_end_key_ids"]}
    bad=(rowbad or bool(unexpected) or obad or fbad or set(proofs)!=set(scopes) or
         set(t["verified_label_scope_ids"])!=set(proofs) or set(t["verified_label_view_shas"])!=view_set or
         set(t["verified_label_prefix_shas"])!=prefix_set or set(t["verified_end_and_closure_key_ids"])!=expected_end or
         set(og)!=view_set or set(fg)!=required_f or set(t["verified_knowledge_at_freeze_shas"])!=required_f)
    source_maps={}
    logical={}
    for sid,entries in scopes.items():
        skeys={k["key_id"] for k in entries}
        try:
            p=proofs.get(sid)
            _need(p is not None and sid in t["verified_label_scope_ids"] and p["view_sha"] in t["verified_label_view_shas"] and
                  p["prefix_digest"] in t["verified_label_prefix_shas"] and skeys<=set(t["verified_end_and_closure_key_ids"]),"ALLOWLIST_MISMATCH")
            sm=_terminal_outcome_scope(context,a,g,policy,p,entries,_terminal_one(og,p["view_sha"]))
        except ReceiptHold:
            invalid.update(skeys);bad=True;continue
        source_maps[sid]=sm
        for key in entries:
            for day in key["key"]["window"]["days"]:
                r=sm[(key["key"]["series_id"],day)]
                cell=r["cell"]
                identity=(cell["series_id"],cell["report_key_id"],day,key["label_cutoff_L"],key["label_vintage_policy"])
                # Independent valid phase/custody/admission may differ. Held rows
                # cannot donate a value; contradiction of eligibility or observed
                # source representative/value invalidates all dependent terminals.
                sig=(r["status"]=="OBSERVED_ELIGIBLE",r["source_sha"],r["actual_decimal"])
                logical.setdefault(identity,[]).append((key["key_id"],sig))
    for values in logical.values():
        if len({v for _,v in values})>1:
            bad=True;invalid.update(k for k,_ in values)
    # Revalidate exact referenced K receipts for all independently eligible local
    # issue contexts. No fake K or null fallback for bad referenced proof.
    for k,key in keys.items():
        if k in invalid:continue
        if k not in issued and k not in never:
            invalid.add(k);bad=True;continue
        if k not in groups:continue
        try:
            row=_terminal_one(groups,k);_terminal_row_common(k,row,key,"LabelRow")
            sid=key["label_scope_id"];p=proofs[sid]
            _need(row["label_scope_id"]==sid and row["label_cutoff_L"]==key["label_cutoff_L"] and
                  row["label_vintage_policy"]==key["label_vintage_policy"] and row["label_view_sha"]==p["view_sha"] and
                  row["label_prefix_digest"]==p["prefix_digest"],"HASH_MISMATCH")
            kd=None;kh=row["knowledge_at_freeze_sha"]
            if k in issued:
                _need(row["occurrence_id"]==issued[k][0]["occurrence_id"],"HASH_MISMATCH")
                if kh is not None:
                    _need(kh in t["verified_knowledge_at_freeze_shas"],"ALLOWLIST_MISMATCH")
                    kd=_terminal_freeze_decision(context,a,policy,k,key,row,issued[k],original,_terminal_one(fg,kh))
                else:
                    # A signed null with a supplied/independently claimed K
                    # for this *same key* is not proof of missing K closure.
                    # Well-shaped decision bytes identify contradictions only;
                    # unverified/unbound/malformed extras cannot donate authority.
                    for dsha,entries in fg.items():
                        if dsha not in t["verified_knowledge_at_freeze_shas"]:continue
                        for entry in entries:
                            try:d=_load_shape(entry[4],"FreezeKnowledgeDecision",policy)
                            except ReceiptHold:continue
                            _need(d["key_id"]!=k,"GRID_INTEGRITY_HOLD")
            else:
                _need(row["occurrence_id"] is None and kh is None,"GRID_INTEGRITY_HOLD")
            source_rows=[source_maps[sid][(key["key"]["series_id"],day)] for day in key["key"]["window"]["days"]]
            _terminal_label_status(row,source_rows,k in issued,kd)
            out[k]=row
        except ReceiptHold:
            bad=True;invalid.add(k)
    invalid.update((set(groups)&allkeys)-set(out))
    return parsed,bad,out,invalid,duplicates,unexpected


def assemble_terminal_counts(context, verified_issue_commitments, expected_label_trust_sha,
                             label_trust_bytes, label_ledger_bytes, allowed_outcome_receipts,
                             freeze_knowledge_decisions):
    """API7 only: exact fictional CountResult bytes, no metrics or actual score.

    verified_issue_commitments is the ORIGINAL exact six-argument API4 replay
    tuple, not a success object. OUTCOME and K remain separately bound, never
    an input to API4/early model roles. Unknown complete G is fixed ReceiptHold.
    On integrity failure, retain independently proof-closed diagnostic terminal
    counts only. Never shrink G, invent an issue/miss, or primary intersection.
    """
    a,reg,g,policy,pre=_context(context)
    allkeys={k["key_id"] for k in g["keys"]}
    fp,fh,f,issued,never,fi,fd,fu=_terminal_issue_projection(context,a,g,pre,policy,verified_issue_commitments)
    lp,lh,l,li,ld,lu=_terminal_label_projection(context,a,g,policy,verified_issue_commitments,issued,never,
        expected_label_trust_sha,label_trust_bytes,label_ledger_bytes,allowed_outcome_receipts,freeze_knowledge_decisions)
    missingf=allkeys-set(f);missingl=allkeys-set(l)
    eligiblef={k for k,r in f.items() if r["status"]=="FORECAST_ISSUED"}
    eligiblel={k for k,r in l.items() if r["status"]=="LABEL_ELIGIBLE"}
    invalid=fi|li
    integrity=fh or lh or not fp or not lp or bool(missingf|missingl|invalid|fd|ld|fu|lu)
    cross=[];intersection=0
    if integrity:disposition="DIAGNOSTIC_GRID_INTEGRITY_HOLD"
    else:
        intersection=len(eligiblef&eligiblel)
        disposition="FICTIONAL_CONDITIONAL_INTERSECTION_ONLY" if intersection else "NOT_SCORABLE_NO_ELIGIBLE_INTERSECTION"
        pairs={}
        for k in allkeys:
            pair=(f[k]["status"],l[k]["status"]);pairs[pair]=pairs.get(pair,0)+1
        for fs in _CATALOG["enums"]["ForecastStatus"]:
            for ls in _CATALOG["enums"]["LabelStatus"]:
                if (fs,ls) in pairs:cross.append({"forecast_status":fs,"label_status":ls,"count":pairs[(fs,ls)]})
    result={"schema":"FX-COUNT-RESULT-1","namespace":"FX_ONLY","study_id":a["study_id"],"authority_sha":context.expected_root_sha,
        "grid_sha":a["grid_sha"],"N_expected":len(allkeys),"N_forecast_terminal_recorded":len(f),"N_label_terminal_recorded":len(l),
        "N_issued_eligible":len(eligiblef),"N_label_eligible":len(eligiblel),"N_scored":intersection,"N_unscored":len(allkeys)-intersection,
        "missing_forecast_keys":sorted(missingf),"missing_label_keys":sorted(missingl),"invalid_expected_keys":sorted(invalid),
        "unexpected_forecast_keys":sorted(fu),"unexpected_label_keys":sorted(lu),"duplicate_forecast_keys":sorted(fd),"duplicate_label_keys":sorted(ld),
        "forecast_ledger_parse_valid":fp,"label_ledger_parse_valid":lp,"cross_tab":cross,"disposition":disposition,"mae":None,"rmse":None}
    _shape("CountResult",result)
    return _terminal_policy_bytes(result,policy)
