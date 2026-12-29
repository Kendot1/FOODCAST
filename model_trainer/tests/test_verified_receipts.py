"""Guarded fictional Stage 1A tests.

Only the approved private R1.2 literal authority/knowledge vectors and tiny
synthetic packet fixtures. No real data/files/clock/network dependencies.
The fixture constructors below belong to tests only; they are not trust
construction APIs in the adapter.
"""
import copy
import hashlib
import json
import unittest

import importlib.util
from pathlib import Path
import sys

# The fixture helper is standalone. Do not import the eager production
# data package (which would load configuration and initialize logging).
_fixture_path = Path(__file__).resolve().parents[1] / "data" / "verified_receipts.py"
_fixture_spec = importlib.util.spec_from_file_location(
    "_foodcast_verified_receipts_fixture", _fixture_path)
if _fixture_spec is None or _fixture_spec.loader is None:
    raise ImportError("FOODCAST fictional receipt fixture is unavailable")
vr = importlib.util.module_from_spec(_fixture_spec)
sys.modules[_fixture_spec.name] = vr
_fixture_spec.loader.exec_module(vr)

# Exact reviewed R1.2 literal oracles and prior canonical byte vectors.
_ORACLES = json.loads('{\n  "authority_canonical_sha256": {\n    "fixture_authority": "8786d335e40bdb42712873f66088f5daf973bb6271fed721431655f24726da98",\n    "fixture_precommit": "a870e977978c014d69271dca53ddbc7e1ca55e814209ccdc31ce70ffeca86505",\n    "grid": "8ebcffaa4275279dde902cbd2a353b46983bef8ba1470ccdd7b7e722f4242c22",\n    "policy": "b7f1e99346acb4316301126359de0c7acc44ff78ace3c904caabfe8fb0be52c4",\n    "registry": "2a85ecbeccbdce3bcc5b9dd4dc6a4cabb42222b8adbd3522ddeb7a56f659a1a0"\n  },\n  "authority_objects": {\n    "fixture_authority": {\n      "actor_grants": [\n        {\n          "actor_id": "FX-ADMITTER",\n          "actor_role": "ADMITTER"\n        },\n        {\n          "actor_id": "FX-CELL_A",\n          "actor_role": "CELL_A"\n        },\n        {\n          "actor_id": "FX-CELL_B",\n          "actor_role": "CELL_B"\n        },\n        {\n          "actor_id": "FX-CLOCK_VERIFIER",\n          "actor_role": "CLOCK_VERIFIER"\n        },\n        {\n          "actor_id": "FX-COLLECTOR",\n          "actor_role": "COLLECTOR"\n        },\n        {\n          "actor_id": "FX-ISSUE_VERIFIER",\n          "actor_role": "ISSUE_VERIFIER"\n        },\n        {\n          "actor_id": "FX-KNOWLEDGE_VERIFIER",\n          "actor_role": "KNOWLEDGE_VERIFIER"\n        },\n        {\n          "actor_id": "FX-MATCHER",\n          "actor_role": "MATCHER"\n        },\n        {\n          "actor_id": "FX-META_A",\n          "actor_role": "META_A"\n        },\n        {\n          "actor_id": "FX-META_B",\n          "actor_role": "META_B"\n        },\n        {\n          "actor_id": "FX-MODEL_FIXTURE_ATTESTOR",\n          "actor_role": "MODEL_FIXTURE_ATTESTOR"\n        },\n        {\n          "actor_id": "FX-OWNER_FIXTURE",\n          "actor_role": "OWNER_FIXTURE"\n        },\n        {\n          "actor_id": "FX-PREFIX_VERIFIER",\n          "actor_role": "PREFIX_VERIFIER"\n        },\n        {\n          "actor_id": "FX-PROOF_A",\n          "actor_role": "PROOF_A"\n        },\n        {\n          "actor_id": "FX-PROOF_B",\n          "actor_role": "PROOF_B"\n        },\n        {\n          "actor_id": "FX-RESOLVER",\n          "actor_role": "RESOLVER"\n        },\n        {\n          "actor_id": "FX-TERMINAL_VERIFIER",\n          "actor_role": "TERMINAL_VERIFIER"\n        }\n      ],\n      "clock_id": "FX-CLOCK",\n      "grid_sha": "8ebcffaa4275279dde902cbd2a353b46983bef8ba1470ccdd7b7e722f4242c22",\n      "namespace": "FX_ONLY",\n      "policy_sha": "b7f1e99346acb4316301126359de0c7acc44ff78ace3c904caabfe8fb0be52c4",\n      "precommit_sha": "a870e977978c014d69271dca53ddbc7e1ca55e814209ccdc31ce70ffeca86505",\n      "protocol_design_sha": "bbbdf277aa6794f5151f185aff475d4e6ff18a02f16b5b8f099593fc171ff76e",\n      "registry_sha": "2a85ecbeccbdce3bcc5b9dd4dc6a4cabb42222b8adbd3522ddeb7a56f659a1a0",\n      "schema": "FX-AUTHORITY-1",\n      "schema_catalog_sha": "4254664f70098b97b1f5062484e00638c9f982aa00bc53a74fd294fc77578cf7",\n      "study_id": "FX-STUDY-HASH-VECTOR",\n      "trust_provider_id": "FX-TRUST-PROVIDER"\n    },\n    "fixture_precommit": {\n      "clock_id": "FX-CLOCK",\n      "fit_scopes": [\n        {\n          "F": 80,\n          "allowed_cells": [\n            {\n              "printed_day": 0,\n              "report_key_id": "c981353a13173a98a510a812d6a05dec17577ac23e2253e3c1a0262b8191d3be",\n              "series_id": "FX-SERIES-A"\n            }\n          ],\n          "fit_scope_id": "FX-FIT-SCOPE-ORIGIN",\n          "origin_id": "FX-ORIGIN-A"\n        }\n      ],\n      "grid_sha": "8ebcffaa4275279dde902cbd2a353b46983bef8ba1470ccdd7b7e722f4242c22",\n      "namespace": "FX_ONLY",\n      "owner_fixture_actor_id": "FX-OWNER_FIXTURE",\n      "policy_sha": "b7f1e99346acb4316301126359de0c7acc44ff78ace3c904caabfe8fb0be52c4",\n      "precommit_seal": {\n        "hi": 2,\n        "lo": 2,\n        "nominal": 2\n      },\n      "protocol_design_sha": "bbbdf277aa6794f5151f185aff475d4e6ff18a02f16b5b8f099593fc171ff76e",\n      "registry_sha": "2a85ecbeccbdce3bcc5b9dd4dc6a4cabb42222b8adbd3522ddeb7a56f659a1a0",\n      "schema": "FX-PRECOMMIT-1",\n      "schema_catalog_sha": "4254664f70098b97b1f5062484e00638c9f982aa00bc53a74fd294fc77578cf7",\n      "study_id": "FX-STUDY-HASH-VECTOR"\n    },\n    "grid": {\n      "expected_key_count": 1,\n      "keys": [\n        {\n          "key": {\n            "horizon": "FX_DAILY",\n            "lead": 1,\n            "origin_id": "FX-ORIGIN-A",\n            "series_id": "FX-SERIES-A",\n            "study_id": "FX-STUDY-HASH-VECTOR",\n            "window": {\n              "days": [\n                3\n              ],\n              "end_exclusive": 200,\n              "onset": 150\n            }\n          },\n          "key_id": "ea6c34fc838257903b9d7859bbdf60f54dcf5d5fe45581332b4ad65a3cebbe81",\n          "label_cutoff_L": 220,\n          "label_scope_id": "FX-LABEL-SCOPE-A",\n          "label_vintage_policy": "LATEST_AUTHORITY_RESOLVED_AT_FX_CUTOFF"\n        }\n      ],\n      "origins": [\n        {\n          "D": 148,\n          "F": 80,\n          "O": 130,\n          "expected_key_ids": [\n            "ea6c34fc838257903b9d7859bbdf60f54dcf5d5fe45581332b4ad65a3cebbe81"\n          ],\n          "history_start_day": 2,\n          "origin_day": 2,\n          "origin_id": "FX-ORIGIN-A"\n        }\n      ],\n      "report_scopes": [\n        {\n          "expected_series_ids": [\n            "FX-SERIES-A"\n          ],\n          "key": {\n            "edition_id": null,\n            "geography": "FX-GEO",\n            "market_scope": "FX-MARKET",\n            "printed_day": 0,\n            "report_family": "FX-REPORT-FAMILY",\n            "report_kind": "FX_DPI",\n            "source_lineage": "FX-LINEAGE"\n          },\n          "report_key_id": "c981353a13173a98a510a812d6a05dec17577ac23e2253e3c1a0262b8191d3be"\n        },\n        {\n          "expected_series_ids": [\n            "FX-SERIES-A"\n          ],\n          "key": {\n            "edition_id": null,\n            "geography": "FX-GEO",\n            "market_scope": "FX-MARKET",\n            "printed_day": 3,\n            "report_family": "FX-REPORT-FAMILY",\n            "report_kind": "FX_DPI",\n            "source_lineage": "FX-LINEAGE"\n          },\n          "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507"\n        },\n        {\n          "expected_series_ids": [\n            "FX-SERIES-A"\n          ],\n          "key": {\n            "edition_id": null,\n            "geography": "FX-GEO",\n            "market_scope": "FX-MARKET",\n            "printed_day": 2,\n            "report_family": "FX-REPORT-FAMILY",\n            "report_kind": "FX_DPI",\n            "source_lineage": "FX-LINEAGE"\n          },\n          "report_key_id": "dc0e22dde1881d02850809424ab6cdd11d7893baa5d21a846b90f9cb29914360"\n        }\n      ],\n      "schema": "FX-GRID-1",\n      "study_id": "FX-STUDY-HASH-VECTOR"\n    },\n    "policy": {\n      "allow_model_execution": false,\n      "allow_news": false,\n      "allow_production": false,\n      "allow_score_calculation": false,\n      "clock_max_width": 5,\n      "equivalence_tie_policy": "EARLIEST_TRUSTED_CAPTURE_THEN_HASH",\n      "fill_enabled": false,\n      "fixture_intersection_policy": "COUNTS_ONLY",\n      "knowledge_policy": "CLOSED_BOTH_CHANNELS_NO_POSSIBLE_PRIOR",\n      "label_vintage_policy": "LATEST_AUTHORITY_RESOLVED_AT_FX_CUTOFF",\n      "max_canonical_bytes": 1048576,\n      "max_events": 4096,\n      "max_expected_keys": 128,\n      "max_json_depth": 32,\n      "max_nodes": 65536,\n      "max_objects": 512,\n      "max_report_candidates": 64,\n      "namespace": "FX_ONLY",\n      "resolver_policy": "UNIQUE_LINEAR_REPORT_GRAPH",\n      "schema": "FX-POLICY-1",\n      "strict_source_upper_before_cutoff": true,\n      "study_id": "FX-STUDY-HASH-VECTOR",\n      "ticks_per_day": 50\n    },\n    "registry": {\n      "entries": [\n        {\n          "commodity_origin": "FX-COMMODITY-ORIGIN",\n          "currency": "FX_CURRENCY",\n          "geography": "FX-GEO",\n          "market_scope": "FX-MARKET",\n          "method": "FX_PREVAILING_MEAN",\n          "model_unit": "FX-KG",\n          "product_category": "FX-CATEGORY",\n          "product_name": "FX-PRODUCT",\n          "product_variant": "FX-VARIANT",\n          "report_family": "FX-REPORT-FAMILY",\n          "series_id": "FX-SERIES-A",\n          "source_cell_definition": "FX-CELL-DEFINITION",\n          "source_lineage": "FX-LINEAGE",\n          "statistic_revision": "FX-STAT-R1",\n          "unit": "FX_KG"\n        }\n      ],\n      "schema": "FX-REGISTRY-1",\n      "study_id": "FX-STUDY-HASH-VECTOR"\n    }\n  },\n  "bounded_future_possible_metadata": {\n    "canonical_sha256": {\n      "expected_preissue_decisions": "5df329a589ab1e120d2acfdfc5e0c8899c5981fa473cf2fe9baab00d64fb1103",\n      "full_witness": "ab8c73d7f9e266eb521fd2480bb08c3a0ff692a6d3ccbcbffdaa341f7e7afbea",\n      "independent_mock_trust": "8147985383190e3a5d4d5e761bafb53aff96b132fae0c9753ff992af7119eb91",\n      "mock_price_free_metadata_event": "f3df7f18d9329d6df0da8787a73e524f15dfb87dfaed83fd61af98bea65cdfaf",\n      "preissue_register": "7f6ed06ade681a1f7ced7d1fc1000ed5d6db10470dbe41e83da227edf2fb5727",\n      "witness_core": "3568ae58e8aed0bd96ee6cf25f6f37cc711e62f45c093b92245a111d6a8b34c4",\n      "witness_proof": "01d81cbea5ac0dc54a447c633e172ba450e236ee643f0bee7f9d3c38e8780057"\n    },\n    "expected_decision": "CLEAR_BOUNDED",\n    "expected_external_mock_trust_sha": "8147985383190e3a5d4d5e761bafb53aff96b132fae0c9753ff992af7119eb91",\n    "objects": {\n      "expected_preissue_decisions": {\n        "gate_anchor": {\n          "hi": 135,\n          "lo": 135,\n          "nominal": 135\n        },\n        "gate_seal": {\n          "hi": 134,\n          "lo": 134,\n          "nominal": 134\n        },\n        "key_decisions": [\n          {\n            "decision": "CLEAR_BOUNDED",\n            "key_id": "ea6c34fc838257903b9d7859bbdf60f54dcf5d5fe45581332b4ad65a3cebbe81",\n            "reason": null,\n            "witness_ids": [\n              "FX-WITNESS-POSSIBLE"\n            ]\n          }\n        ],\n        "origin_id": "FX-ORIGIN-A",\n        "planned_issuance_window": {\n          "hi": 141,\n          "lo": 140,\n          "nominal": 140\n        },\n        "register_sha": "7f6ed06ade681a1f7ced7d1fc1000ed5d6db10470dbe41e83da227edf2fb5727",\n        "schema": "FX-KNOWLEDGE-DECISIONS-1.1",\n        "study_id": "FX-STUDY-HASH-VECTOR",\n        "trust_slice_sha": "8147985383190e3a5d4d5e761bafb53aff96b132fae0c9753ff992af7119eb91"\n      },\n      "full_witness": {\n        "availability": {\n          "hi": 155,\n          "lo": 151,\n          "nominal": 153\n        },\n        "candidate_id": "FX-CANDIDATE-POSSIBLE",\n        "channel": "INPUT_DISCOVERY",\n        "component_day": 3,\n        "content_sha": "efe830d5631f474571e7d2a9c717ac88cd6befa6f8d5f7ec5a6e11e8f7b23cf8",\n        "evidence": "BOUNDED_POSSIBLE",\n        "kind": "PLAUSIBLE_UNRESOLVED",\n        "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507",\n        "series_id": "FX-SERIES-A",\n        "witness_event_id": "f3df7f18d9329d6df0da8787a73e524f15dfb87dfaed83fd61af98bea65cdfaf",\n        "witness_id": "FX-WITNESS-POSSIBLE",\n        "witness_proof_sha": "01d81cbea5ac0dc54a447c633e172ba450e236ee643f0bee7f9d3c38e8780057"\n      },\n      "independent_mock_trust": {\n        "all_witness_ids": [\n          "FX-WITNESS-POSSIBLE"\n        ],\n        "authority_sha": "8786d335e40bdb42712873f66088f5daf973bb6271fed721431655f24726da98",\n        "complete_verified": true,\n        "gate_anchor": {\n          "hi": 135,\n          "lo": 135,\n          "nominal": 135\n        },\n        "gate_seal": {\n          "hi": 134,\n          "lo": 134,\n          "nominal": 134\n        },\n        "inventory_sha": "329abb9baa37ef43bd224b734bb7f6a5fbf25b52238b6ff2ca939c5f557ce2da",\n        "origin_id": "FX-ORIGIN-A",\n        "planned_issuance_window": {\n          "hi": 141,\n          "lo": 140,\n          "nominal": 140\n        },\n        "preissue_closure_evidence_id": "FX-PRE-K-CLOSURE-POSSIBLE",\n        "register_sha": "7f6ed06ade681a1f7ced7d1fc1000ed5d6db10470dbe41e83da227edf2fb5727",\n        "schema": "FX-KNOWLEDGE-TRUST-1.1",\n        "verifier_actor_id": "FX-KNOWLEDGE_VERIFIER",\n        "witness_proof_shas": [\n          "01d81cbea5ac0dc54a447c633e172ba450e236ee643f0bee7f9d3c38e8780057"\n        ],\n        "witness_proofs": [\n          {\n            "clock_id": "FX-CLOCK",\n            "evidence_anchor": {\n              "hi": 125,\n              "lo": 125,\n              "nominal": 125\n            },\n            "evidence_observation": {\n              "hi": 123,\n              "lo": 123,\n              "nominal": 123\n            },\n            "evidence_seal": {\n              "hi": 124,\n              "lo": 124,\n              "nominal": 124\n            },\n            "exact_witness_core_sha": "3568ae58e8aed0bd96ee6cf25f6f37cc711e62f45c093b92245a111d6a8b34c4",\n            "independently_verified": true,\n            "verifier_actor_id": "FX-KNOWLEDGE_VERIFIER",\n            "witness_event_id": "f3df7f18d9329d6df0da8787a73e524f15dfb87dfaed83fd61af98bea65cdfaf",\n            "witness_id": "FX-WITNESS-POSSIBLE"\n          }\n        ]\n      },\n      "mock_price_free_metadata_event": {\n        "actual_metadata_observation": {\n          "hi": 123,\n          "lo": 123,\n          "nominal": 123\n        },\n        "candidate_id": "FX-CANDIDATE-POSSIBLE",\n        "evidence_kind": "BOUNDED_POSSIBLE",\n        "mock_metadata_event_id": "FX-METADATA-POSSIBLE",\n        "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507"\n      },\n      "preissue_register": {\n        "expected_key_ids": [\n          "ea6c34fc838257903b9d7859bbdf60f54dcf5d5fe45581332b4ad65a3cebbe81"\n        ],\n        "inventory": [\n          {\n            "component": {\n              "day": 3,\n              "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507",\n              "series_id": "FX-SERIES-A"\n            },\n            "input_channel_witness_ids": [\n              "FX-WITNESS-POSSIBLE"\n            ],\n            "outcome_channel_witness_ids": []\n          }\n        ],\n        "namespace": "FX_ONLY",\n        "origin_id": "FX-ORIGIN-A",\n        "planned_issuance_window": {\n          "hi": 141,\n          "lo": 140,\n          "nominal": 140\n        },\n        "schema": "FX-KNOWLEDGE-REGISTER-1.1",\n        "study_id": "FX-STUDY-HASH-VECTOR",\n        "witnesses": [\n          {\n            "availability": {\n              "hi": 155,\n              "lo": 151,\n              "nominal": 153\n            },\n            "candidate_id": "FX-CANDIDATE-POSSIBLE",\n            "channel": "INPUT_DISCOVERY",\n            "component_day": 3,\n            "content_sha": "efe830d5631f474571e7d2a9c717ac88cd6befa6f8d5f7ec5a6e11e8f7b23cf8",\n            "evidence": "BOUNDED_POSSIBLE",\n            "kind": "PLAUSIBLE_UNRESOLVED",\n            "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507",\n            "series_id": "FX-SERIES-A",\n            "witness_event_id": "f3df7f18d9329d6df0da8787a73e524f15dfb87dfaed83fd61af98bea65cdfaf",\n            "witness_id": "FX-WITNESS-POSSIBLE",\n            "witness_proof_sha": "01d81cbea5ac0dc54a447c633e172ba450e236ee643f0bee7f9d3c38e8780057"\n          }\n        ]\n      },\n      "witness_core": {\n        "availability": {\n          "hi": 155,\n          "lo": 151,\n          "nominal": 153\n        },\n        "candidate_id": "FX-CANDIDATE-POSSIBLE",\n        "channel": "INPUT_DISCOVERY",\n        "component_day": 3,\n        "content_sha": "efe830d5631f474571e7d2a9c717ac88cd6befa6f8d5f7ec5a6e11e8f7b23cf8",\n        "evidence": "BOUNDED_POSSIBLE",\n        "kind": "PLAUSIBLE_UNRESOLVED",\n        "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507",\n        "series_id": "FX-SERIES-A",\n        "witness_event_id": "f3df7f18d9329d6df0da8787a73e524f15dfb87dfaed83fd61af98bea65cdfaf",\n        "witness_id": "FX-WITNESS-POSSIBLE"\n      },\n      "witness_proof": {\n        "clock_id": "FX-CLOCK",\n        "evidence_anchor": {\n          "hi": 125,\n          "lo": 125,\n          "nominal": 125\n        },\n        "evidence_observation": {\n          "hi": 123,\n          "lo": 123,\n          "nominal": 123\n        },\n        "evidence_seal": {\n          "hi": 124,\n          "lo": 124,\n          "nominal": 124\n        },\n        "exact_witness_core_sha": "3568ae58e8aed0bd96ee6cf25f6f37cc711e62f45c093b92245a111d6a8b34c4",\n        "independently_verified": true,\n        "verifier_actor_id": "FX-KNOWLEDGE_VERIFIER",\n        "witness_event_id": "f3df7f18d9329d6df0da8787a73e524f15dfb87dfaed83fd61af98bea65cdfaf",\n        "witness_id": "FX-WITNESS-POSSIBLE"\n      }\n    },\n    "synthetic_object_bytes_ascii": "FX-DOC-POSSIBLE",\n    "synthetic_object_sha256": "efe830d5631f474571e7d2a9c717ac88cd6befa6f8d5f7ec5a6e11e8f7b23cf8"\n  },\n  "expected_independent_authority_sha": "8786d335e40bdb42712873f66088f5daf973bb6271fed721431655f24726da98",\n  "known_actual_earlier": {\n    "canonical_sha256": {\n      "expected_preissue_decisions": "1552eb924d008f59987c8b826ffe47e3f1249c327774ef2bb7823caa82799de3",\n      "full_witness": "ad6cac7731de5fb0aa1f76e68ceec2c87b668e8302ab21520d9587089db41ee2",\n      "independent_mock_trust": "679ddced0f3fbab6a6c6b8bf5aeaa13513c60fa70cb19ae585dc5747487c5aaf",\n      "mock_price_free_metadata_event": "793237b5782e7fd58866d859c9d53313afef8edb14714636739b3d87dabaa00f",\n      "preissue_register": "382d3aef4fc283dfca502f679d1bba1f8d662211bf1cd7f8483ff370a2e94f6c",\n      "witness_core": "99582774647f112f8b5c179617fa7f7cc8431d15e9254a61e9474babc829f34a",\n      "witness_proof": "194c28d1b947ce22fce96a40850b3901db613c54af735d93b1c9c7325f65524e"\n    },\n    "expected_decision": "KNOWN_TARGET_HELD",\n    "expected_external_mock_trust_sha": "679ddced0f3fbab6a6c6b8bf5aeaa13513c60fa70cb19ae585dc5747487c5aaf",\n    "objects": {\n      "expected_preissue_decisions": {\n        "gate_anchor": {\n          "hi": 135,\n          "lo": 135,\n          "nominal": 135\n        },\n        "gate_seal": {\n          "hi": 134,\n          "lo": 134,\n          "nominal": 134\n        },\n        "key_decisions": [\n          {\n            "decision": "KNOWN_TARGET_HELD",\n            "key_id": "ea6c34fc838257903b9d7859bbdf60f54dcf5d5fe45581332b4ad65a3cebbe81",\n            "reason": "KNOWN_TARGET",\n            "witness_ids": [\n              "FX-WITNESS-KNOWN"\n            ]\n          }\n        ],\n        "origin_id": "FX-ORIGIN-A",\n        "planned_issuance_window": {\n          "hi": 141,\n          "lo": 140,\n          "nominal": 140\n        },\n        "register_sha": "382d3aef4fc283dfca502f679d1bba1f8d662211bf1cd7f8483ff370a2e94f6c",\n        "schema": "FX-KNOWLEDGE-DECISIONS-1.1",\n        "study_id": "FX-STUDY-HASH-VECTOR",\n        "trust_slice_sha": "679ddced0f3fbab6a6c6b8bf5aeaa13513c60fa70cb19ae585dc5747487c5aaf"\n      },\n      "full_witness": {\n        "availability": {\n          "hi": 112,\n          "lo": 112,\n          "nominal": 112\n        },\n        "candidate_id": "FX-CANDIDATE-KNOWN",\n        "channel": "INPUT_DISCOVERY",\n        "component_day": 3,\n        "content_sha": "06ba4b1b1b8ca8eda43140e7eaaf0fa18b12e66d54952a7fe3243e917b9855d0",\n        "evidence": "EXACT_TRUSTED",\n        "kind": "OBSERVED",\n        "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507",\n        "series_id": "FX-SERIES-A",\n        "witness_event_id": "793237b5782e7fd58866d859c9d53313afef8edb14714636739b3d87dabaa00f",\n        "witness_id": "FX-WITNESS-KNOWN",\n        "witness_proof_sha": "194c28d1b947ce22fce96a40850b3901db613c54af735d93b1c9c7325f65524e"\n      },\n      "independent_mock_trust": {\n        "all_witness_ids": [\n          "FX-WITNESS-KNOWN"\n        ],\n        "authority_sha": "8786d335e40bdb42712873f66088f5daf973bb6271fed721431655f24726da98",\n        "complete_verified": true,\n        "gate_anchor": {\n          "hi": 135,\n          "lo": 135,\n          "nominal": 135\n        },\n        "gate_seal": {\n          "hi": 134,\n          "lo": 134,\n          "nominal": 134\n        },\n        "inventory_sha": "05449d2748d0836bc8a506d2825319c42c848927025422d153945d7e236c8350",\n        "origin_id": "FX-ORIGIN-A",\n        "planned_issuance_window": {\n          "hi": 141,\n          "lo": 140,\n          "nominal": 140\n        },\n        "preissue_closure_evidence_id": "FX-PRE-K-CLOSURE-KNOWN",\n        "register_sha": "382d3aef4fc283dfca502f679d1bba1f8d662211bf1cd7f8483ff370a2e94f6c",\n        "schema": "FX-KNOWLEDGE-TRUST-1.1",\n        "verifier_actor_id": "FX-KNOWLEDGE_VERIFIER",\n        "witness_proof_shas": [\n          "194c28d1b947ce22fce96a40850b3901db613c54af735d93b1c9c7325f65524e"\n        ],\n        "witness_proofs": [\n          {\n            "clock_id": "FX-CLOCK",\n            "evidence_anchor": {\n              "hi": 125,\n              "lo": 125,\n              "nominal": 125\n            },\n            "evidence_observation": {\n              "hi": 123,\n              "lo": 123,\n              "nominal": 123\n            },\n            "evidence_seal": {\n              "hi": 124,\n              "lo": 124,\n              "nominal": 124\n            },\n            "exact_witness_core_sha": "99582774647f112f8b5c179617fa7f7cc8431d15e9254a61e9474babc829f34a",\n            "independently_verified": true,\n            "verifier_actor_id": "FX-KNOWLEDGE_VERIFIER",\n            "witness_event_id": "793237b5782e7fd58866d859c9d53313afef8edb14714636739b3d87dabaa00f",\n            "witness_id": "FX-WITNESS-KNOWN"\n          }\n        ]\n      },\n      "mock_price_free_metadata_event": {\n        "actual_metadata_observation": {\n          "hi": 123,\n          "lo": 123,\n          "nominal": 123\n        },\n        "candidate_id": "FX-CANDIDATE-KNOWN",\n        "evidence_kind": "EXACT_TRUSTED",\n        "mock_metadata_event_id": "FX-METADATA-KNOWN",\n        "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507"\n      },\n      "preissue_register": {\n        "expected_key_ids": [\n          "ea6c34fc838257903b9d7859bbdf60f54dcf5d5fe45581332b4ad65a3cebbe81"\n        ],\n        "inventory": [\n          {\n            "component": {\n              "day": 3,\n              "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507",\n              "series_id": "FX-SERIES-A"\n            },\n            "input_channel_witness_ids": [\n              "FX-WITNESS-KNOWN"\n            ],\n            "outcome_channel_witness_ids": []\n          }\n        ],\n        "namespace": "FX_ONLY",\n        "origin_id": "FX-ORIGIN-A",\n        "planned_issuance_window": {\n          "hi": 141,\n          "lo": 140,\n          "nominal": 140\n        },\n        "schema": "FX-KNOWLEDGE-REGISTER-1.1",\n        "study_id": "FX-STUDY-HASH-VECTOR",\n        "witnesses": [\n          {\n            "availability": {\n              "hi": 112,\n              "lo": 112,\n              "nominal": 112\n            },\n            "candidate_id": "FX-CANDIDATE-KNOWN",\n            "channel": "INPUT_DISCOVERY",\n            "component_day": 3,\n            "content_sha": "06ba4b1b1b8ca8eda43140e7eaaf0fa18b12e66d54952a7fe3243e917b9855d0",\n            "evidence": "EXACT_TRUSTED",\n            "kind": "OBSERVED",\n            "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507",\n            "series_id": "FX-SERIES-A",\n            "witness_event_id": "793237b5782e7fd58866d859c9d53313afef8edb14714636739b3d87dabaa00f",\n            "witness_id": "FX-WITNESS-KNOWN",\n            "witness_proof_sha": "194c28d1b947ce22fce96a40850b3901db613c54af735d93b1c9c7325f65524e"\n          }\n        ]\n      },\n      "witness_core": {\n        "availability": {\n          "hi": 112,\n          "lo": 112,\n          "nominal": 112\n        },\n        "candidate_id": "FX-CANDIDATE-KNOWN",\n        "channel": "INPUT_DISCOVERY",\n        "component_day": 3,\n        "content_sha": "06ba4b1b1b8ca8eda43140e7eaaf0fa18b12e66d54952a7fe3243e917b9855d0",\n        "evidence": "EXACT_TRUSTED",\n        "kind": "OBSERVED",\n        "report_key_id": "cb40345f3769d4e55613bc8341185b36ceab2da3e2ccf6624dd4c69cb04fc507",\n        "series_id": "FX-SERIES-A",\n        "witness_event_id": "793237b5782e7fd58866d859c9d53313afef8edb14714636739b3d87dabaa00f",\n        "witness_id": "FX-WITNESS-KNOWN"\n      },\n      "witness_proof": {\n        "clock_id": "FX-CLOCK",\n        "evidence_anchor": {\n          "hi": 125,\n          "lo": 125,\n          "nominal": 125\n        },\n        "evidence_observation": {\n          "hi": 123,\n          "lo": 123,\n          "nominal": 123\n        },\n        "evidence_seal": {\n          "hi": 124,\n          "lo": 124,\n          "nominal": 124\n        },\n        "exact_witness_core_sha": "99582774647f112f8b5c179617fa7f7cc8431d15e9254a61e9474babc829f34a",\n        "independently_verified": true,\n        "verifier_actor_id": "FX-KNOWLEDGE_VERIFIER",\n        "witness_event_id": "793237b5782e7fd58866d859c9d53313afef8edb14714636739b3d87dabaa00f",\n        "witness_id": "FX-WITNESS-KNOWN"\n      }\n    },\n    "synthetic_object_bytes_ascii": "FX-DOC-KNOWN",\n    "synthetic_object_sha256": "06ba4b1b1b8ca8eda43140e7eaaf0fa18b12e66d54952a7fe3243e917b9855d0"\n  },\n  "note": "Author-prepared exact canonical digest vectors in restricted ASCII+safe-integer domain, not implementing a validator or real verifier. Fictional independent expected trust object pins literal witnesses. Known earlier synthetic observation intentionally holds (no numeric output). Bounded possible future metadata not real release. Actual-through-I no-gap certificate constructed later as in exact trace; no future certificate digest in preissue manifests.",\n  "schema": "FX-WITNESS-CONSTRUCTION-ORACLES-R12",\n  "status": "LITERAL_EXPECTED_CANONICAL_DIGEST_VECTORS_ONLY_NOT_VALIDATOR_RUN"\n}\n')
_JCS = json.loads('{"V1": {"alternate_transport": "{ \\"e\\":null, \\"d\\":false,\\"c\\":9007199254740991,\\"b\\":\\"\\\\u00e9\\\\ud834\\\\udd1e\\",\\"a\\":\\"\\\\b\\\\t\\\\u000a\\\\f\\\\r\\\\\\"\\\\\\\\\\" }", "description": "Canonical closed ASCII record with control characters, literal non-ASCII string, max safe integer, false/null values. Independent expected UTF-8 canonical bytes computed during artifact packaging; not a validator test.", "expected_canonical_json": "{\\"a\\":\\"\\\\b\\\\t\\\\n\\\\f\\\\r\\\\\\"\\\\\\\\\\",\\"b\\":\\"é𝄞\\",\\"c\\":9007199254740991,\\"d\\":false,\\"e\\":null}", "expected_canonical_sha256": "4002c0ca413748189aed82e114fa22c279387c09ef62554426f72ffbe29891b3", "expected_canonical_utf8_hex": "7b2261223a225c625c745c6e5c665c725c225c5c222c2262223a22c3a9f09d849e222c2263223a393030373139393235343734303939312c2264223a66616c73652c2265223a6e756c6c7d"}, "V2": {"alternate_transport": "{\\"z\\":\\"\\\\u4e2d\\",\\"a\\":[null,true,-9007199254740991,\\"\\\\u0000\\"]}", "description": "Canonical array order retained; ASCII field name order known under restricted schema; exact escaping and negative safe integer.", "expected_canonical_json": "{\\"a\\":[null,true,-9007199254740991,\\"\\\\u0000\\"],\\"z\\":\\"中\\"}", "expected_canonical_sha256": "cfe1d1956f2dd091c8d4806ff1df3d608c2b305361067d43099d2c6bd2f52b5f", "expected_canonical_utf8_hex": "7b2261223a5b6e756c6c2c747275652c2d393030373139393235343734303939312c225c7530303030225d2c227a223a22e4b8ad227d"}}')


def wire(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode()


def digest(v):
    return hashlib.sha256(wire(v)).hexdigest()


def point(lo, hi=None):
    return {"lo":lo,"nominal":lo,"hi":lo if hi is None else hi}


def auth_objects():
    return copy.deepcopy(_ORACLES["authority_objects"])


def root_context(objs=None, expected=None):
    x=auth_objects() if objs is None else objs
    return vr.parse_authority(expected or _ORACLES["expected_independent_authority_sha"],
        wire(x["fixture_authority"]),wire(x["registry"]),wire(x["grid"]),
        wire(x["policy"]),wire(x["fixture_precommit"]))


def repin_independent_fixture(x):
    """A separate mock authority variant for deeper semantic rejection tests.
    Not a production path or a repair of a received untrusted packet."""
    a=x["fixture_authority"];p=x["fixture_precommit"]
    for k in ("registry","grid","policy"):
        a[k+"_sha"]=p[k+"_sha"]=digest(x[k])
    a["precommit_sha"]=digest(p)
    return digest(a)


class ReceiptTest(unittest.TestCase):
    def hold(self, why, call, *args, **kwargs):
        with self.assertRaises(vr.ReceiptHold) as caught:
            call(*args,**kwargs)
        self.assertEqual(str(caught.exception),why)


class CanonicalTests(ReceiptTest):
    def test_retained_jcs_vectors_exact(self):
        for name,vec in _JCS.items():
            with self.subTest(vector=name):
                b=vec["alternate_transport"].encode()
                actual=vr.parse_canonical_fixture_json(b)
                self.assertEqual(actual.hex(),vec["expected_canonical_utf8_hex"])
                self.assertEqual(hashlib.sha256(actual).hexdigest(),vec["expected_canonical_sha256"])

    def test_duplicate_escaped_keys_and_invalid_json(self):
        for b in (b'{"a":1,"a":2}',b'{"a":1,"\\u0061":2}',
                  b'{"x":{"a":0,"a":1}}',b'\xef\xbb\xbf{"a":1}',b'{"x":"\\ud800"}',
                  b'{"x":NaN}',b'{"x":Infinity}',b'{"x":1.0}',b'{"x":1e1}',b'{"x":-0}',
                  b'{"x":9007199254740992}',b'{"x":01}',b'{"x":"\xff"}',b'{"x":1]'):
            with self.subTest(fixture=b):
                self.hold("INVALID_JSON",vr.parse_canonical_fixture_json,b)

    def test_restricted_ascii_keys_and_safe_integers(self):
        self.hold("SCHEMA_UNSUPPORTED",vr.parse_canonical_fixture_json,'{"é":1}'.encode())
        self.assertEqual(vr.parse_canonical_fixture_json(b'{"d":9007199254740991,"a":false}'),
                         b'{"a":false,"d":9007199254740991}')
        self.hold("SCHEMA_UNSUPPORTED",vr.canonical_bytes,{"n":1.25})

    def test_resource_bounds(self):
        self.hold("RESOURCE_LIMIT",vr.parse_canonical_fixture_json,b'['*33+b'0'+b']'*33)
        self.hold("RESOURCE_LIMIT",vr.parse_canonical_fixture_json,b'{"x":"'+b'a'*257+b'"}')
        self.hold("RESOURCE_LIMIT",vr.parse_canonical_fixture_json,b' '*4194305)
        self.hold("RESOURCE_LIMIT",vr.parse_canonical_fixture_json,
                  b'['+b','.join([b'0']*65537)+b']')


    def test_public_overhard_canonical_caps_match_independent_repros(self):
        long_str="A"*257
        self.hold("RESOURCE_LIMIT",vr.canonical_bytes,{"x":long_str},string_limit=257)
        self.hold("RESOURCE_LIMIT",vr.canonical_hash,{"x":long_str},string_limit=257)
        depth=0
        for _ in range(33): depth=[depth]
        self.hold("RESOURCE_LIMIT",vr.canonical_bytes,depth,depth_limit=40)
        self.hold("RESOURCE_LIMIT",vr.canonical_bytes,[0]*65536,node_limit=70000)
        self.hold("RESOURCE_LIMIT",vr.canonical_bytes,["A"*256]*4200,byte_limit=1200000)

    def test_public_canonical_caps_primitive_positive_bounded_before_domain(self):
        ceilings={"byte_limit":1048576,"depth_limit":32,"node_limit":65536,"string_limit":256}
        class IntSubclass(int): pass
        for call in (vr.canonical_bytes,vr.canonical_hash):
            for key,maximum in ceilings.items():
                for invalid in (None,True,False,0,-1,1.0,"1",IntSubclass(1),maximum+1):
                    with self.subTest(helper=call.__name__,limit=key,invalid_type=type(invalid).__name__):
                        # Invalid cap is rejected before touching unsupported value.
                        self.hold("RESOURCE_LIMIT",call,object(),**{key:invalid})
                self.hold("RESOURCE_LIMIT",call,{"x":1},**{key:maximum+1})

    def test_public_canonical_caps_honor_lower_limits_and_exact_ceilings(self):
        value={"x":1}
        measured=b'{"x":1}'
        self.assertEqual(vr.canonical_bytes(value,byte_limit=7,node_limit=3,string_limit=1,depth_limit=1),measured)
        self.assertEqual(vr.canonical_hash(value,byte_limit=7,node_limit=3,string_limit=1,depth_limit=1),hashlib.sha256(measured).hexdigest())
        self.assertEqual(vr.canonical_bytes(value,byte_limit=1048576,node_limit=65536,string_limit=256,depth_limit=32),measured)
        self.hold("RESOURCE_LIMIT",vr.canonical_bytes,value,byte_limit=6)
        self.hold("RESOURCE_LIMIT",vr.canonical_bytes,value,node_limit=2)
        self.hold("RESOURCE_LIMIT",vr.canonical_bytes,{"x":"AAA"},string_limit=2)
        self.hold("RESOURCE_LIMIT",vr.canonical_bytes,{"x":[1]},depth_limit=1)


class AuthorityTests(ReceiptTest):
    def test_exact_r12_oracle_root(self):
        ctx=root_context()
        self.assertEqual(ctx.expected_root_sha,_ORACLES["expected_independent_authority_sha"])
        self.assertEqual(ctx.scope_status,"FICTIONAL_AUTHORITY_PREFLIGHT_ONLY")

    def test_context_root_tamper(self):
        x=auth_objects();x["fixture_authority"]["study_id"]="FX-WRONG"
        self.hold("AUTHORITY_MISMATCH",root_context,x)

    def test_self_consistent_wrong_protocol(self):
        x=auth_objects()
        x["fixture_authority"]["protocol_design_sha"]="0"*64
        x["fixture_precommit"]["protocol_design_sha"]="0"*64
        pin=repin_independent_fixture(x)
        self.hold("AUTHORITY_MISMATCH",root_context,x,pin)

    def test_registry_wrong_digest(self):
        x=auth_objects();x["registry"]["entries"][0]["product_name"]="FX-OTHER"
        self.hold("AUTHORITY_MISMATCH",root_context,x)

    def test_authority_exact_fields_and_types(self):
        for key,val in (("schema","FX-AUTHORITY-UNKNOWN"),("namespace","REAL"),("extra",True)):
            x=auth_objects();x["fixture_authority"][key]=val
            self.hold("SCHEMA_MISMATCH",root_context,x,digest(x["fixture_authority"]))
        x=auth_objects();x["policy"]["max_nodes"]=True
        pin=repin_independent_fixture(x)
        self.hold("SCHEMA_MISMATCH",root_context,x,pin)

    def test_registry_tuple_collision(self):
        x=auth_objects();r=copy.deepcopy(x["registry"]["entries"][0])
        r["series_id"]="FX-SERIES-B";r["source_cell_definition"]="FX-OTHER-CELL"
        x["registry"]["entries"].append(r)
        pin=repin_independent_fixture(x)
        self.hold("GRID_INTEGRITY_HOLD",root_context,x,pin)

    def test_wrong_exact_grid_key_and_scope(self):
        x=auth_objects();x["grid"]["keys"][0]["key_id"]="a"*64
        x["grid"]["origins"][0]["expected_key_ids"]=["a"*64]
        pin=repin_independent_fixture(x)
        self.hold("GRID_INTEGRITY_HOLD",root_context,x,pin)
        x=auth_objects();x["grid"]["report_scopes"][0]["expected_series_ids"]=["FX-UNKNOWN"]
        pin=repin_independent_fixture(x)
        self.hold("GRID_INTEGRITY_HOLD",root_context,x,pin)

    def test_grid_window_or_foreign_study(self):
        x=auth_objects();k=x["grid"]["keys"][0]
        k["key"]["window"]["onset"]+=1
        k["key_id"]=digest(k["key"]);x["grid"]["origins"][0]["expected_key_ids"]=[k["key_id"]]
        pin=repin_independent_fixture(x)
        self.hold("GRID_INTEGRITY_HOLD",root_context,x,pin)

    def test_clock_and_limits(self):
        x=auth_objects();x["fixture_precommit"]["precommit_seal"]={"lo":1,"nominal":2,"hi":12}
        pin=repin_independent_fixture(x)
        self.hold("CHRONOLOGY_INVALID",root_context,x,pin)
        x=auth_objects();x["policy"]["clock_max_width"]=6
        pin=repin_independent_fixture(x)
        self.hold("RESOURCE_LIMIT",root_context,x,pin)

    def test_no_forged_context(self):
        ctx=root_context()
        forged=vr.FictionalAuthority(ctx.expected_root_sha,ctx.authority_bytes,ctx.registry_bytes,
                                   ctx.grid_bytes,ctx.policy_bytes,ctx.precommit_bytes,object())
        self.hold("AUTHORITY_MISMATCH",vr.preflight_feature_packet,forged,"0"*64,b"{}",b"{}")


class PacketFixture:
    """Constructs only one selected role packet and independently pinned proofs."""
    def __init__(self,purpose="FEATURE",discovery=False,capture=False,late=False,equal_edge=False,missing_capture_edge=False):
        self.purpose=purpose
        x=auth_objects();a=x["fixture_authority"];g=x["grid"];pre=x["fixture_precommit"]
        self.ctx=root_context();self.study=a["study_id"];self.authority_sha=self.ctx.expected_root_sha
        self.phase="FX-PHASE-"+purpose.replace("_","-")
        self.origin=g["origins"][0]["origin_id"];self.sid=x["registry"]["entries"][0]["series_id"]
        if purpose=="FEATURE":
            self.day=2;self.C=130;self.scope=self.origin
            extra={"origin_id":self.origin};schema="FX-FEATURE-PACKET-1";access="FEATURE_ONLY"
        elif purpose=="FIT_LABEL":
            f=pre["fit_scopes"][0];self.day=0;self.C=f["F"];self.scope=f["fit_scope_id"]
            extra={"origin_id":self.origin,"fit_scope_id":self.scope};schema="FX-FIT-LABEL-PACKET-1";access="FIT_LABEL_ONLY"
        else:
            k=g["keys"][0];self.day=3;self.C=k["label_cutoff_L"];self.scope=k["label_scope_id"]
            extra={"label_scope_id":self.scope};schema="FX-OUTCOME-LABEL-PACKET-1";access="OUTCOME_LABEL_ONLY"
        self.report=next(r["report_key_id"] for r in g["report_scopes"] if r["key"]["printed_day"]==self.day)
        self.cell={"report_key_id":self.report,"series_id":self.sid,"printed_day":self.day}
        self.packet={"schema":schema,"namespace":"FX_ONLY","study_id":self.study,
            "phase_id":self.phase,**extra,"index":{},"open_envelopes":[],"objects":[]}
        self.entries=[];self.actors=[];self.clocks=[];self.orders=[];self.candidates=[]
        self.permits=[];self.readbacks=[];self.end_proofs=[]
        if purpose!="FEATURE":
            end=50*(self.day+1)
            self.end_proofs=[{"cell_id":digest(self.cell),"end_tick":end,
                "proven_end_observation":point(end),"proof_id":"FX-END-PROOF",
                "verifier_actor_id":"FX-TERMINAL_VERIFIER","independently_verified":True,
                "proof_seal":point(end+1),"proof_anchor":point(end+2),"clock_id":a["clock_id"]}]
        if discovery:
            # Metadata-only discovery and capture proof in the feature day.
            assert purpose=="FEATURE"
            pbytes="FX-PROOF-A"
            self.objects_append("FX-PROOF-OBJECT","PROOF","METADATA",pbytes,None)
            t=100
            ds=self.event("REPORT_DISCOVERY",{"candidate_id":"FX-CANDIDATE-A","report_key_id":self.report,
                "nature":"INITIAL","known_content_sha":None,"proof_object_id":"FX-PROOF-OBJECT"},
                "COLLECTOR","NONE",[],(t,t,t+1,self.C if late else t+2))
            self.candidates.append("FX-CANDIDATE-A")
            if capture:
                b="FX-REPORT-OBJECT-B"
                self.objects_append("FX-REPORT-OBJECT","REPORT",access,b,None)
                obs=point(t+4)
                cp=self.event("CAPTURE_ATTEMPT",{"candidate_id":"FX-CANDIDATE-A","report_key_id":self.report,
                    "attempt_id":"FX-ATTEMPT-A","result":"COMPLETE_SUCCESS","object_id":"FX-REPORT-OBJECT",
                    "content_sha":hashlib.sha256(b.encode()).hexdigest(),"length_bytes":len(b),
                    "complete_observation":obs},"COLLECTOR","NONE",[] if missing_capture_edge else [ds],
                    (t+1 if equal_edge else t+3,t+4,t+5,t+6))
                self.readbacks.append({"object_id":"FX-REPORT-OBJECT","content_sha":hashlib.sha256(b.encode()).hexdigest(),
                    "length_bytes":len(b),"candidate_id":"FX-CANDIDATE-A","report_key_id":self.report,
                    "capture_event_id":cp,"independently_verified":True,"complete_observation":obs,
                    "verifier_actor_id":"FX-PREFIX_VERIFIER"})
                if equal_edge:self.orders.append({"predecessor_event_id":ds,"successor_event_id":cp,
                         "same_tick":t+1,"verified":True})
        self.finalize()

    def objects_append(self,oid,kind,access,b,sid):
        self.packet["objects"].append({"object_id":oid,"bytes_ascii":b})
        self.permits.append({"object_id":oid,"kind":kind,"access":access,
          "content_sha":hashlib.sha256(b.encode()).hexdigest(),"length_bytes":len(b),
          "scope_report_key_id":self.report,"scope_series_id":sid,"scope_day":self.day})

    def event(self,tag,p,actor,wire_role,deps,times):
        seq=len(self.entries)+1
        by={r["event_id"]:r for r in self.entries}
        dependencies=[{"event_id":d,"event_type":by[d]["header"]["event_type"],
                      "payload_sha":by[d]["payload_sha"],"wire_role":by[d]["header"]["wire_role"]}
                      for d in sorted(deps)]
        hd={"schema":"FX-EVENT-1","study_id":self.study,"protocol_sha":vr.PROTOCOL_DESIGN_SHA,
            "precommit_sha":json.loads(self.ctx.authority_bytes)["precommit_sha"],"event_seq":seq,
            "previous_event_id":self.entries[-1]["event_id"] if self.entries else None,
            "event_type":tag,"wire_role":wire_role,"dependency_refs":dependencies,
            "times":{k:point(t) for k,t in zip(("start","complete","seal","anchor_observed"),times)},
            "clock_evidence_id":f"FX-CLOCK-EVIDENCE-{seq}","actor_id":"FX-"+actor,
            "actor_role":actor,"actor_attestation_id":f"FX-ACTOR-SEAL-{seq}"}
        eid=digest({"header":hd,"payload":p})
        self.entries.append({"header":hd,"event_id":eid,"payload_sha":digest(p),"projection":"OPEN"})
        self.packet["open_envelopes"].append({"header":hd,"payload":p,"event_id":eid})
        self.actors.append({"attestation_id":hd["actor_attestation_id"],"event_id":eid,"actor_id":hd["actor_id"],
                            "actor_role":actor,"verified":True})
        self.clocks.append({"clock_evidence_id":hd["clock_evidence_id"],"event_id":eid,
                            "clock_id":"FX-CLOCK","times":hd["times"],"verified":True})
        return eid

    def finalize(self):
        terminal=self.entries[-1]["event_id"] if self.entries else None
        index={"schema":"FX-PREFIX-INDEX-1","study_id":self.study,"purpose":self.purpose,
               "phase_id":self.phase,"cutoff_C":self.C,"terminal_seq":len(self.entries),
               "terminal_event_id":terminal,"entries":self.entries}
        self.packet["index"]=index
        ids=sorted(r["event_id"] for r in self.entries if r["projection"]=="OPEN")
        opaque=sorted(r["event_id"] for r in self.entries if r["projection"]=="OPAQUE")
        cs=[{"report_key_id":self.report,"candidate_ids":sorted(self.candidates)}]
        close={"schema":"FX-PREFIX-CLOSURE-1","closure_id":"FX-CLOSURE-A","study_id":self.study,
               "purpose":self.purpose,"phase_id":self.phase,"cutoff_C":self.C,
               "index_sha":digest(index),"terminal_seq":len(self.entries),"terminal_event_id":terminal,
               "candidate_sets":cs,"expected_report_key_ids":[self.report],"opaque_event_ids":opaque,
               "open_event_ids":ids,"collector_inventory_sha":digest(cs),"authority_sha":self.authority_sha,
               "boundary_evidence_id":"FX-BOUNDARY-A","verifier_actor_id":"FX-PREFIX_VERIFIER",
               "complete_verified":True,"scope_id":self.scope}
        self.trust={"schema":"FX-PREFIX-TRUST-1","authority_sha":self.authority_sha,"phase_id":self.phase,
                    "purpose":self.purpose,"cutoff_C":self.C,"index_sha":digest(index),"closure":close,
                    "object_permits":sorted(self.permits,key=lambda x:x["object_id"]),
                    "actors":sorted(self.actors,key=lambda x:x["event_id"]),
                    "clocks":sorted(self.clocks,key=lambda x:x["event_id"]),
                    "same_tick_orders":self.orders,"opaque_verified_event_ids":opaque,"scope_id":self.scope,
                    "allowed_cell_ids":[digest(self.cell)],"object_readbacks":self.readbacks,
                    "target_end_proofs":self.end_proofs}
        self.packet["objects"].sort(key=lambda x:x["object_id"])
        self.expected=digest(self.trust)

    def call(self, packet_bytes=None, trust=None, expected=None):
        # A separately constructed trusted variant is explicit in tests;
        # default use preserves original independently pinned mock digest.
        fn={"FEATURE":vr.preflight_feature_packet,"FIT_LABEL":vr.preflight_fit_label_packet,
            "OUTCOME_LABEL":vr.preflight_outcome_label_packet}[self.purpose]
        return fn(self.ctx,expected or self.expected,wire(self.trust if trust is None else trust),
                  wire(self.packet) if packet_bytes is None else packet_bytes)


class PrefixTests(ReceiptTest):
    def test_feature_packet_empty_closed_fixture_not_numeric_view(self):
        f=PacketFixture()
        out=f.call()
        self.assertEqual(out.status,"FICTIONAL_ENVELOPE_PREFLIGHT_ONLY")
        self.assertFalse(out.observation_eligibility_established)
        self.assertEqual((out.event_count,out.candidate_count),(0,0))
        self.assertNotIn("value_decimal",repr(out))

    def test_valid_feature_open_discovery_and_capture(self):
        f=PacketFixture(discovery=True,capture=True)
        out=f.call()
        self.assertEqual((out.event_count,out.open_count,out.object_count,out.candidate_count),(2,2,2,1))
        self.assertFalse(out.observation_eligibility_established)

    def test_role_packet_separate_constructor_and_reject_wrong_kind(self):
        # The early API receives only feature packet/trust; later constructor
        # isn't invoked and no combined dataset exists.
        built=[]
        def make_outcome():
            built.append("OUTCOME")
            return PacketFixture("OUTCOME_LABEL")
        early=PacketFixture()
        early.call()
        self.assertEqual(built,[])
        fit=PacketFixture("FIT_LABEL")
        self.assertEqual(fit.call().purpose,"FIT_LABEL")
        later=make_outcome()
        self.assertEqual(later.call().purpose,"OUTCOME_LABEL")
        self.hold("SCHEMA_MISMATCH",vr.preflight_feature_packet,early.ctx,early.expected,
                  wire(early.trust),wire(later.packet))

    def test_prefix_trust_not_self_selected(self):
        f=PacketFixture(discovery=True)
        x=copy.deepcopy(f.trust);x["closure"]["candidate_sets"][0]["candidate_ids"]=[]
        self.hold("AUTHORITY_MISMATCH",f.call,None,x)

    def test_independently_pinned_omitted_candidate_fails(self):
        f=PacketFixture(discovery=True)
        x=copy.deepcopy(f.trust);x["closure"]["candidate_sets"][0]["candidate_ids"]=[]
        x["closure"]["collector_inventory_sha"]=digest(x["closure"]["candidate_sets"])
        self.hold("PREFIX_INCOMPLETE",f.call,None,x,digest(x))

    def test_event_payload_changed_after_pin(self):
        f=PacketFixture(discovery=True);p=copy.deepcopy(f.packet)
        p["open_envelopes"][0]["payload"]["candidate_id"]="FX-WRONG"
        self.hold("HASH_MISMATCH",f.call,wire(p))

    def test_timestamp_anchor_at_cutoff_held(self):
        f=PacketFixture(discovery=True,late=True)
        self.hold("CHRONOLOGY_INVALID",f.call)

    def test_exact_epoch_equality_proof(self):
        f=PacketFixture(discovery=True,capture=True,equal_edge=True)
        self.assertEqual(f.call().event_count,2)
        x=copy.deepcopy(f.trust);x["same_tick_orders"]=[]
        self.hold("CHRONOLOGY_INVALID",f.call,None,x,digest(x))

    def test_permission_and_byte_hash_mismatch(self):
        f=PacketFixture(discovery=True,capture=True)
        p=copy.deepcopy(f.packet)
        p["objects"][1]["bytes_ascii"]="FX-TAMPERED"
        self.hold("HASH_MISMATCH",f.call,wire(p))
        x=copy.deepcopy(f.trust);x["object_permits"][1]["access"]="OUTCOME_LABEL_ONLY"
        self.hold("ROLE_ACCESS_DENIED",f.call,None,x,digest(x))

    def test_required_readback_and_external_target_end_proof(self):
        f=PacketFixture(discovery=True,capture=True)
        x=copy.deepcopy(f.trust);x["object_readbacks"]=[]
        self.hold("ALLOWLIST_MISMATCH",f.call,None,x,digest(x))
        later=PacketFixture("OUTCOME_LABEL")
        x=copy.deepcopy(later.trust);x["target_end_proofs"][0]["proof_seal"]=point(199)
        self.hold("CHRONOLOGY_INVALID",later.call,None,x,digest(x))

    def test_role_scope_end_proof_required(self):
        f=PacketFixture("FIT_LABEL");x=copy.deepcopy(f.trust);x["target_end_proofs"]=[]
        self.hold("ROLE_ACCESS_DENIED",f.call,None,x,digest(x))

    def test_reordered_transport_same_prefix_different_raw_custody(self):
        f=PacketFixture(discovery=True)
        old=f.call();raw=json.dumps(f.packet,ensure_ascii=False,indent=2).encode()
        new=f.call(raw)
        self.assertEqual(old.prefix_digest,new.prefix_digest)
        self.assertNotEqual(old.packet_sha256,new.packet_sha256)

    def test_relevant_open_discovery_opaque_but_candidate_inventory_retained(self):
        f=PacketFixture(discovery=True)
        f.entries[0]["projection"]="OPAQUE";f.packet["open_envelopes"]=[]
        f.finalize()
        self.hold("PREFIX_INCOMPLETE",f.call)

    def test_wrong_actor_or_clock_pins(self):
        f=PacketFixture(discovery=True);x=copy.deepcopy(f.trust)
        x["actors"][0]["actor_role"]="CELL_A"
        self.hold("AUTHORITY_MISMATCH",f.call,None,x,digest(x))

    def test_missing_discovery_proof_permit_bounded_even_with_trusted_variant(self):
        f=PacketFixture(discovery=True)
        packet=copy.deepcopy(f.packet);packet["objects"]=[]
        t=copy.deepcopy(f.trust);t["object_permits"]=[]
        self.hold("ALLOWLIST_MISMATCH",f.call,wire(packet),t,digest(t))

    def test_open_mixed_capture_attempt_duplicate_identity_independent_repro(self):
        def append_failed(attempt):
            f=PacketFixture(discovery=True,capture=True)
            p={"candidate_id":"FX-CANDIDATE-A","report_key_id":f.report,"attempt_id":attempt,
               "result":"TRANSPORT_FAILURE","object_id":None,"content_sha":None,
               "length_bytes":None,"complete_observation":None}
            f.event("CAPTURE_ATTEMPT",p,"COLLECTOR","NONE",[f.entries[0]["event_id"]],(108,109,110,111))
            f.finalize()
            return f
        self.hold("DEPENDENCY_INVALID",append_failed("FX-ATTEMPT-A").call)
        positive=append_failed("FX-ATTEMPT-B").call()
        self.assertEqual(positive.event_count,3)
        self.assertFalse(positive.observation_eligibility_established)

    def test_open_failed_attempt_identity_global_across_candidates(self):
        f=PacketFixture(discovery=True,capture=True)
        f.objects_append("FX-PROOF-OBJECT-B","PROOF","METADATA","FX-PROOF-B",None)
        d=f.event("REPORT_DISCOVERY",{"candidate_id":"FX-CANDIDATE-B","report_key_id":f.report,
             "nature":"PLAUSIBLE_COMPETING","known_content_sha":None,"proof_object_id":"FX-PROOF-OBJECT-B"},
             "COLLECTOR","NONE",[],(108,108,109,110))
        f.candidates.append("FX-CANDIDATE-B")
        p={"candidate_id":"FX-CANDIDATE-B","report_key_id":f.report,"attempt_id":"FX-ATTEMPT-A",
           "result":"NOT_AVAILABLE","object_id":None,"content_sha":None,"length_bytes":None,
           "complete_observation":None}
        f.event("CAPTURE_ATTEMPT",p,"COLLECTOR","NONE",[d],(111,112,113,114))
        f.finalize()
        self.hold("DEPENDENCY_INVALID",f.call)

    def test_open_complete_success_requires_exact_report_permit_and_bytes_independent_repro(self):
        f=PacketFixture(discovery=True,capture=True)
        q=copy.deepcopy(f.trust);p=copy.deepcopy(f.packet)
        q["object_permits"]=[v for v in q["object_permits"] if v["object_id"]!="FX-REPORT-OBJECT"]
        p["objects"]=[v for v in p["objects"] if v["object_id"]!="FX-REPORT-OBJECT"]
        self.hold("ALLOWLIST_MISMATCH",f.call,wire(p),q,digest(q))
        self.hold("ALLOWLIST_MISMATCH",f.call,wire(p))
        positive=f.call()
        self.assertEqual(positive.object_count,2)
        self.assertFalse(positive.observation_eligibility_established)

    def test_open_complete_success_wrong_report_object_readback_not_substitutable(self):
        f=PacketFixture(discovery=True,capture=True)
        q=copy.deepcopy(f.trust);p=copy.deepcopy(f.packet)
        # Exact same bytes under a different permitted object identifier is not
        # the reviewed OPEN capture's object. Trusted variant remains hypothetical.
        for r in q["object_permits"]:
            if r["object_id"]=="FX-REPORT-OBJECT": r["object_id"]="FX-REPORT-OBJECT-Z"
        for r in p["objects"]:
            if r["object_id"]=="FX-REPORT-OBJECT": r["object_id"]="FX-REPORT-OBJECT-Z"
        self.hold("ALLOWLIST_MISMATCH",f.call,wire(p),q,digest(q))
        q=copy.deepcopy(f.trust)
        q["object_readbacks"][0]["object_id"]="FX-PROOF-OBJECT"
        self.hold("ALLOWLIST_MISMATCH",f.call,None,q,digest(q))

    def test_opaque_capture_keeps_closed_commitment_without_opening_role_bytes(self):
        f=PacketFixture(discovery=True,capture=True)
        # Exact opaque commitment, separate independently pinned synthetic
        # readback proof; no OPEN capture payload or raw role object available.
        f.entries[-1]["projection"]="OPAQUE"
        f.packet["open_envelopes"]=f.packet["open_envelopes"][:-1]
        f.permits=[v for v in f.permits if v["object_id"]!="FX-REPORT-OBJECT"]
        f.packet["objects"]=[v for v in f.packet["objects"] if v["object_id"]!="FX-REPORT-OBJECT"]
        f.finalize()
        actual=f.call()
        self.assertEqual(actual.event_count,2)
        self.assertEqual(actual.open_count,1)
        self.assertEqual(actual.object_count,1)
        self.assertFalse(actual.observation_eligibility_established)

    def test_missing_capture_required_edge(self):
        f=PacketFixture(discovery=True,capture=True,missing_capture_edge=True)
        self.hold("DEPENDENCY_INVALID",f.call)

    def test_open_outcome_numeric_tag_rejected_by_early_feature_api(self):
        f=PacketFixture()
        # Deliberately malformed synthetic wrong-role packet; valid callers
        # never materialize this role payload in a feature packet.
        p={"candidate_id":"FX-CANDIDATE-FORBIDDEN","cell":f.cell,
           "content_sha":"a"*64,"meta_match_event_id":"b"*64,"purpose":"OUTCOME_LABEL",
           "slot":"A","locator":{"cell_id":digest(f.cell),"locator_id":"FX-LOCATOR","content_sha":"a"*64},
           "token":{"token_kind":"NUMERIC_EXACT","value_decimal":"1.25","raw_lexeme":"1.25"},
           "verdict":"ACCEPT"}
        f.event("OUTCOME_CELL_REVIEW",p,"CELL_A","TARGET_LABEL",[],(100,100,101,102))
        f.finalize()
        self.hold("ROLE_ACCESS_DENIED",f.call)


class KnowledgeTests(ReceiptTest):
    def get_vector(self,name="bounded_future_possible_metadata"):
        return copy.deepcopy(_ORACLES[name])

    def invoke(self,v,expected=None):
        a=v["objects"]
        return vr.check_preissue_knowledge(root_context(),
            expected or v["expected_external_mock_trust_sha"],
            wire(a["independent_mock_trust"]),wire(a["preissue_register"]))

    def independent_variant(self,v,core_update=None,proof_update=None):
        """Trusted hypothetical variant maintains exact hash DAG for negative
        chronology/schema tests; not a runtime re-signing of untrusted data."""
        a=v["objects"];c=a["witness_core"];p=a["witness_proof"]
        if core_update:c.update(core_update)
        if proof_update:p.update(proof_update)
        p["exact_witness_core_sha"]=digest(c)
        a["full_witness"]={**c,"witness_proof_sha":digest(p)}
        reg=a["preissue_register"];reg["witnesses"]=[a["full_witness"]]
        t=a["independent_mock_trust"];t["register_sha"]=digest(reg)
        t["witness_proof_shas"]=[digest(p)];t["witness_proofs"]=[p]
        v["expected_external_mock_trust_sha"]=digest(t)
        return v

    def test_exact_known_and_bounded_possible_r12_vectors(self):
        for name in ("known_actual_earlier","bounded_future_possible_metadata"):
            v=self.get_vector(name);out=self.invoke(v)
            self.assertEqual(out,wire(v["objects"]["expected_preissue_decisions"]))
            self.assertEqual(hashlib.sha256(out).hexdigest(),v["canonical_sha256"]["expected_preissue_decisions"])
            self.assertNotIn(b"value_decimal",out)
            self.assertNotIn(b"actual_issue",out)

    def test_old_overwide_interval_rejected_even_independently_pinned(self):
        v=self.independent_variant(self.get_vector(),{"availability":{"lo":151,"nominal":155,"hi":160}})
        self.hold("CHRONOLOGY_INVALID",self.invoke,v)

    def test_presealed_future_actual_rejected(self):
        v=self.independent_variant(self.get_vector(),{"kind":"OBSERVED","evidence":"EXACT_TRUSTED"})
        self.hold("CHRONOLOGY_INVALID",self.invoke,v)

    def test_reversed_external_proof(self):
        v=self.independent_variant(self.get_vector(),proof_update={"evidence_anchor":point(123)})
        self.hold("CHRONOLOGY_INVALID",self.invoke,v)

    def test_possible_overlap_and_unresolved(self):
        v=self.independent_variant(self.get_vector(),{"availability":{"lo":139,"nominal":140,"hi":142}})
        self.assertEqual(json.loads(self.invoke(v))["key_decisions"][0]["decision"],"ISSUE_TIME_UNCERTAIN")
        v=self.independent_variant(self.get_vector(),{"evidence":"UNRESOLVED_POSSIBLE","availability":None})
        self.assertEqual(json.loads(self.invoke(v))["key_decisions"][0]["decision"],"ISSUE_TIME_UNCERTAIN")

    def test_witness_core_proof_tamper_with_pinned_hypothetical_register(self):
        v=self.get_vector();a=v["objects"];r=a["preissue_register"]
        r["witnesses"][0]["candidate_id"]="FX-TAMPERED"
        a["independent_mock_trust"]["register_sha"]=digest(r)
        self.hold("HASH_MISMATCH",self.invoke,v,digest(a["independent_mock_trust"]))

    def test_missing_inventory_witness(self):
        v=self.get_vector();a=v["objects"];r=a["preissue_register"];t=a["independent_mock_trust"]
        r["inventory"][0]["input_channel_witness_ids"]=[]
        t["inventory_sha"]=digest(r["inventory"]);t["register_sha"]=digest(r)
        self.hold("PREFIX_INCOMPLETE",self.invoke,v,digest(t))

    def test_late_gate_and_no_actual_certificate_early(self):
        v=self.get_vector();t=v["objects"]["independent_mock_trust"]
        t["gate_anchor"]=point(141)
        self.hold("CHRONOLOGY_INVALID",self.invoke,v,digest(t))
        v=self.get_vector();t=v["objects"]["independent_mock_trust"]
        t["actual_boundary_proof_id"]="FX-ACTUAL-LATER"
        self.hold("SCHEMA_MISMATCH",self.invoke,v,digest(t))

    def test_complete_empty_metadata_inventory_bounded_not_actual_issue(self):
        v=self.get_vector();a=v["objects"];r=a["preissue_register"];t=a["independent_mock_trust"]
        r["witnesses"]=[];r["inventory"][0]["input_channel_witness_ids"]=[]
        t["all_witness_ids"]=[];t["witness_proof_shas"]=[];t["witness_proofs"]=[]
        t["register_sha"]=digest(r);t["inventory_sha"]=digest(r["inventory"])
        out=json.loads(self.invoke(v,digest(t)))
        self.assertEqual(out["key_decisions"][0],{"key_id":r["expected_key_ids"][0],
                         "decision":"CLEAR_BOUNDED","reason":None,"witness_ids":[]})
        self.assertNotIn("actual_issue",out)

    def test_both_price_free_channels_retain_earlier_witness(self):
        v=self.get_vector();known=self.get_vector("known_actual_earlier")
        known=self.independent_variant(known,{"channel":"OUTCOME_METADATA"})
        a=v["objects"];ka=known["objects"]
        r=a["preissue_register"];tr=a["independent_mock_trust"]
        r["witnesses"]=sorted([a["full_witness"],ka["full_witness"]],key=lambda w:w["witness_id"])
        r["inventory"][0]["outcome_channel_witness_ids"]=[ka["full_witness"]["witness_id"]]
        tr["witness_proofs"]=sorted([a["witness_proof"],ka["witness_proof"]],key=lambda w:w["witness_id"])
        tr["all_witness_ids"]=[w["witness_id"] for w in r["witnesses"]]
        tr["witness_proof_shas"]=sorted(digest(w) for w in tr["witness_proofs"])
        tr["register_sha"]=digest(r);tr["inventory_sha"]=digest(r["inventory"])
        out=json.loads(self.invoke(v,digest(tr)))
        self.assertEqual(out["key_decisions"][0]["decision"],"KNOWN_TARGET_HELD")
        self.assertEqual(out["key_decisions"][0]["witness_ids"],tr["all_witness_ids"])

    def test_cross_witness_proof_transplant(self):
        v=self.get_vector();a=v["objects"];r=a["preissue_register"];t=a["independent_mock_trust"]
        t["witness_proofs"][0]["witness_event_id"]="a"*64
        ph=digest(t["witness_proofs"][0])
        t["witness_proof_shas"]=[ph];r["witnesses"][0]["witness_proof_sha"]=ph
        t["register_sha"]=digest(r)
        self.hold("HASH_MISMATCH",self.invoke,v,digest(t))



class SemanticFixture(PacketFixture):
    """Closed synthetic fixture with exact authority/prefix and only one role."""
    def __init__(self,purpose="FEATURE",two_series=False):
        super().__init__(purpose=purpose)
        x=auth_objects()
        if two_series:
            assert purpose=="FEATURE"
            b=copy.deepcopy(x["registry"]["entries"][0]);b.update({"series_id":"FX-SERIES-B",
                "product_variant":"FX-VARIANT-B","source_cell_definition":"FX-CELL-DEFINITION-B"})
            x["registry"]["entries"].append(b)
            for scope in x["grid"]["report_scopes"]:scope["expected_series_ids"].append(b["series_id"])
            key=copy.deepcopy(x["grid"]["keys"][0]);key["key"]["series_id"]=b["series_id"];key["key_id"]=digest(key["key"])
            x["grid"]["keys"].append(key);x["grid"]["keys"].sort(key=lambda row:row["key_id"])
            x["grid"]["expected_key_count"]=2
            x["grid"]["origins"][0]["expected_key_ids"]=sorted(row["key_id"] for row in x["grid"]["keys"])
            roots=repin_independent_fixture(x)
            self.ctx=root_context(x,roots);self.authority_sha=self.ctx.expected_root_sha
        self.authority_obj=x
        self.report_scope=next(r for r in x["grid"]["report_scopes"] if r["report_key_id"]==self.report)
        self.cells_all=[{"report_key_id":self.report,"series_id":sid,"printed_day":self.day}
                        for sid in self.report_scope["expected_series_ids"]]
        self.tick={"FEATURE":100,"FIT_LABEL":32,"OUTCOME_LABEL":150}[purpose]
        self.records={};self.matches={}
        self.access={"FEATURE":"FEATURE_ONLY","FIT_LABEL":"FIT_LABEL_ONLY","OUTCOME_LABEL":"OUTCOME_LABEL_ONLY"}[purpose]
        self.tag={"FEATURE":"FEATURE","FIT_LABEL":"FIT","OUTCOME_LABEL":"OUTCOME"}[purpose]
        self.role="FEATURE" if purpose=="FEATURE" else "TARGET_LABEL"
        self.finalize()

    def finalize(self):
        self.readbacks.sort(key=lambda row:row["capture_event_id"])
        super().finalize()
        if hasattr(self,"cells_all"):
            self.trust["allowed_cell_ids"]=sorted(digest(c) for c in self.cells_all)
            self.expected=digest(self.trust)

    def ev(self,tag,p,actor,deps=(),role="NONE",at=None):
        tick=self.tick if at is None else at
        assert tick<self.C
        assert tick>=self.tick
        self.tick=tick+1
        return self.event(tag,p,actor,role,deps,(tick,tick,tick,tick))

    def discover(self,name,known=None):
        candidate="FX-CANDIDATE-"+name;proof="FX-DISC-PROOF-"+name
        self.objects_append(proof,"PROOF","METADATA","FX-DISC-PROOF-BYTES-"+name,None)
        d=self.ev("REPORT_DISCOVERY",{"candidate_id":candidate,"report_key_id":self.report,"nature":"INITIAL" if not self.records else "PLAUSIBLE_COMPETING",
                  "known_content_sha":known,"proof_object_id":proof},"COLLECTOR")
        self.candidates.append(candidate);self.records[name]={"candidate":candidate,"discovery":d,"sha":known,"snapshot":None}
        return self.records[name]

    def capture(self,name,raw=None,fail=False):
        rec=self.records[name];candidate=rec["candidate"]
        fields={"candidate_id":candidate,"report_key_id":self.report,"attempt_id":"FX-ATTEMPT-"+name+str(self.tick)}
        if fail:
            self.ev("CAPTURE_ATTEMPT",dict(fields,result="NOT_AVAILABLE",object_id=None,
                    content_sha=None,length_bytes=None,complete_observation=None),"COLLECTOR",[rec["discovery"]])
            return
        raw=raw or "FX-REPORT-BYTES-"+name
        observable=point(self.tick);oid="FX-REPORT-OBJECT-"+name+str(self.tick);sha=hashlib.sha256(raw.encode()).hexdigest()
        self.objects_append(oid,"REPORT",self.access,raw,None)
        cp=self.ev("CAPTURE_ATTEMPT",dict(fields,result="COMPLETE_SUCCESS",object_id=oid,content_sha=sha,
            length_bytes=len(raw),complete_observation=observable),"COLLECTOR",[rec["discovery"]])
        self.readbacks.append({"object_id":oid,"content_sha":sha,"length_bytes":len(raw),"candidate_id":candidate,
          "report_key_id":self.report,"capture_event_id":cp,"independently_verified":True,
          "complete_observation":observable,"verifier_actor_id":"FX-PREFIX_VERIFIER"})
        snap=self.ev("SNAPSHOT_HELD",{"candidate_id":candidate,"report_key_id":self.report,"content_sha":sha,
              "object_id":oid,"capture_event_id":cp},"COLLECTOR",[cp])
        rec.update({"sha":sha,"snapshot":snap,"capture":cp,"object_id":oid})

    def metadata(self,name,bad=False):
        rec=self.records[name];candidate=rec["candidate"];sha=rec["sha"];snap=rec["snapshot"]
        critical=self.authority_obj["registry"]["entries"][0]
        shared={"candidate_id":candidate,"report_key_id":self.report,"content_sha":sha,
                "printed_day":self.day,"source_scope_sha":digest(self.report_scope),
                "method":critical["method"],"statistic_revision":critical["statistic_revision"],
                "currency":critical["currency"],"unit":critical["unit"],"roster_context_id":"FX-ROSTER-CONTEXT",
                "snapshot_event_id":snap,"verdict":"ACCEPT"}
        if bad:shared["source_scope_sha"]="b"*64
        ra=self.ev("REPORT_META_REVIEW",dict(shared,slot="A"),"META_A",[snap])
        rb=self.ev("REPORT_META_REVIEW",dict(shared,slot="B"),"META_B",[snap])
        rec["meta"]=self.ev("REPORT_META_MATCH",{"candidate_id":candidate,"report_key_id":self.report,
                  "content_sha":sha,"review_A":ra,"review_B":rb,"verdict":"MATCHED_HELD_NOT_ADMITTED"},
                  "MATCHER",[ra,rb])
        return rec["meta"]

    @staticmethod
    def token(value=None,kind="NUMERIC_EXACT"):
        return {"token_kind":kind,"raw_lexeme":value,"value_decimal":value}

    def cell_match(self,name,value="1.2",series="FX-SERIES-A",kind="NUMERIC_EXACT",other=None,bad_locator=False,raw_mismatch=False,before_end=False):
        rec=self.records[name];cell=next(c for c in self.cells_all if c["series_id"]==series);cid=digest(cell)
        if self.purpose!="FEATURE" and not before_end:
            self.tick=max(self.tick,self.end_proofs[0]["proof_anchor"]["hi"]+1)
        tok=self.token(value,kind);tokb=tok if other is None else self.token(other,kind)
        if raw_mismatch:tok={"token_kind":"NUMERIC_EXACT","raw_lexeme":"9","value_decimal":value};tokb=tok
        loc={"cell_id":"a"*64 if bad_locator else cid,"locator_id":"FX-LOCATOR-"+series,"content_sha":rec["sha"]}
        shared={"candidate_id":rec["candidate"],"content_sha":rec["sha"],"cell":cell,"purpose":self.purpose,
                "meta_match_event_id":rec["meta"],"locator":loc,"verdict":"ACCEPT"}
        ra=self.ev(self.tag+"_CELL_REVIEW",dict(shared,slot="A",token=tok),"CELL_A",[rec["meta"]],self.role)
        rb=self.ev(self.tag+"_CELL_REVIEW",dict(shared,slot="B",token=tokb),"CELL_B",[rec["meta"]],self.role)
        m={"candidate_id":rec["candidate"],"content_sha":rec["sha"],"cell":cell,"purpose":self.purpose,
           "review_A":ra,"review_B":rb,"verdict":"MATCHED_HELD_NOT_ADMITTED" if tok==tokb else "DISAGREEMENT_HELD"}
        eid=self.ev(self.tag+"_CELL_MATCH",m,"MATCHER",[ra,rb],self.role)
        self.matches[(name,series)]=eid;return eid

    def full(self,name,value="1.2",series="FX-SERIES-A",raw=None,admit=False,kind="NUMERIC_EXACT"):
        self.discover(name);self.capture(name,raw);self.metadata(name);self.cell_match(name,value,series,kind)
        if admit:self.admit(name,series)
        return self.records[name]

    def admit(self,name,series="FX-SERIES-A",resolution_ids=(),bad_authority=False):
        rec=self.records[name];cell=next(c for c in self.cells_all if c["series_id"]==series)
        mid=self.matches[(name,series)]
        p={"candidate_id":rec["candidate"],"content_sha":rec["sha"],"cell":cell,"purpose":self.purpose,
           "authority_sha":"a"*64 if bad_authority else self.authority_sha,
           "decision":"ADMITTED_FEATURE" if self.purpose=="FEATURE" else "ADMITTED_TARGET_LABEL",
           "match_event_id":mid,"applicable_resolution_event_ids":sorted(resolution_ids)}
        return self.ev(("FEATURE" if self.purpose=="FEATURE" else self.purpose)+"_ADMISSION",p,
                       "ADMITTER",[mid,*resolution_ids],self.role)

    def relation(self,id,left,right=None,kind="AUTHORITY_CONFIRMED_SUPERSEDES",pair_series=(),bad_scope=False,extra_dep=None):
        l=self.records[left];r=self.records[right] if right is not None else None
        proof="FX-RELATION-PROOF-"+id;raw="FX-RELATION-PROOF-BYTES-"+id
        self.objects_append(proof,"PROOF","METADATA",raw,None)
        pairs=[]
        for series in pair_series:
            cell=next(c for c in self.cells_all if c["series_id"]==series)
            pairs.append({"cell_id":digest(cell),"left_match_event_id":self.matches[(left,series)],
                          "right_match_event_id":self.matches[(right,series)]})
        pairs.sort(key=lambda p:p["cell_id"])
        a={"assertion_kind":kind,"relation_id":"FX-RELATION-"+id,"left_candidate_id":l["candidate"],
           "left_content_sha":l["sha"],"right_candidate_id":r["candidate"] if r else None,"right_content_sha":r["sha"] if r else None,
           "report_key_id":self.report,"scope_series_ids":[] if bad_scope else self.report_scope["expected_series_ids"],
           "proof_object_id":proof,"proof_sha":hashlib.sha256(raw.encode()).hexdigest(),"equivalence_pairs":pairs}
        deps=[l["discovery"]]+([l["snapshot"]] if l["snapshot"] else [])
        if r:deps.extend([r["discovery"]]+([r["snapshot"]] if r["snapshot"] else []))
        for p in pairs:deps.extend((p["left_match_event_id"],p["right_match_event_id"]))
        if extra_dep:deps.append(extra_dep)
        deps=list(set(deps))
        pa=self.ev("REPORT_PROOF_REVIEW",{"assertion":a,"slot":"A","verdict":"ACCEPT"},"PROOF_A",deps)
        pb=self.ev("REPORT_PROOF_REVIEW",{"assertion":a,"slot":"B","verdict":"ACCEPT"},"PROOF_B",deps)
        return self.ev("REPORT_RESOLUTION",{"assertion":a,"decision":"ACCEPTED","proof_A":pa,"proof_B":pb},
                       "RESOLVER",[pa,pb])

    def source_view(self,packet_bytes=None,trust=None,expected=None):
        self.finalize()
        fn={"FEATURE":vr.build_feature_source_view,"FIT_LABEL":vr.build_fit_label_source_view,
            "OUTCOME_LABEL":vr.build_outcome_label_source_view}[self.purpose]
        return fn(self.ctx,expected or self.expected,wire(self.trust if trust is None else trust),
                  wire(self.packet) if packet_bytes is None else packet_bytes)

    def decoded(self):
        result=self.source_view()
        return json.loads(result.view_bytes),json.loads(result.graph_bytes),json.loads(result.custody_bytes)


class SemanticSourceTests(ReceiptTest):
    def assert_held_row(self,row,status,label=False):
        self.assertEqual(row["status"],status);self.assertFalse(row["is_observed"])
        for k in ("source_sha","candidate_id","admission_id"):self.assertIsNone(row[k])
        if label:self.assertIsNone(row["actual_decimal"]);self.assertNotIn("value_decimal",row)
        else:
            self.assertIsNone(row["value_decimal"]);self.assertIsNone(row["observed_price_decimal"])
            self.assertEqual(row["value_kind"],"UNAVAILABLE");self.assertNotIn("actual_decimal",row)

    def test_stage1b_closed_empty_dense_history_not_zero(self):
        f=SemanticFixture(two_series=True);v,g,c=f.decoded()
        self.assertEqual(len(v["rows"]),2);self.assertEqual(g[0]["status"],"REPORT_EMPTY")
        for row in v["rows"]:self.assert_held_row(row,"NO_OBSERVATION_IN_COMPLETE_SCOPE")
        self.assertEqual(c["view_sha"],digest(v));self.assertEqual(c["prefix_digest"],v["prefix_digest"])

    def test_stage1b_exact_feature_observed_with_source_graph_and_custody(self):
        f=SemanticFixture();f.full("A",admit=True);v,g,c=f.decoded();row=v["rows"][0]
        self.assertEqual(g[0]["status"],"REPORT_RESOLVED")
        self.assertEqual(row["status"],"OBSERVED_ELIGIBLE");self.assertTrue(row["is_observed"])
        self.assertEqual(row["value_decimal"],row["observed_price_decimal"]);self.assertEqual(row["value_decimal"],"1.2")
        self.assertEqual(row["value_kind"],"OBSERVED");self.assertNotIn("actual_decimal",row)
        self.assertEqual(row["source_sha"],f.records["A"]["sha"])
        self.assertEqual(row["candidate_id"],f.records["A"]["candidate"]);self.assertEqual(row["report_resolution_sha"],digest(g[0]))
        self.assertEqual(c["raw_packet_sha"],hashlib.sha256(wire(f.packet)).hexdigest());self.assertEqual(c["view_sha"],digest(v))
        alt=f.source_view(json.dumps(f.packet,indent=2).encode())
        self.assertEqual(alt.view_bytes,wire(v));self.assertEqual(alt.graph_bytes,wire(g))
        self.assertNotEqual(alt.custody_bytes,wire(c));self.assertEqual(json.loads(alt.custody_bytes)["view_sha"],c["view_sha"])

    def test_stage1b_fit_and_outcome_only_separate_actual_label_fields(self):
        for purpose in ("FIT_LABEL","OUTCOME_LABEL"):
            with self.subTest(purpose=purpose):
                f=SemanticFixture(purpose);f.full("A","2.1",admit=True);v,g,c=f.decoded();row=v["rows"][0]
                self.assertEqual(v["purpose"],purpose);self.assertEqual(row["actual_decimal"],"2.1")
                self.assertTrue(row["is_observed"]);self.assertNotIn("value_decimal",row)
                self.assertNotIn("observed_price_decimal",row);self.assertNotIn("actual_issue",v)
                self.assertEqual(c["view_sha"],digest(v))
                self.hold("SCHEMA_MISMATCH",vr.build_feature_source_view,f.ctx,f.expected,wire(f.trust),wire(f.packet))

    def test_stage1b_feature_visible_failed_competing_candidate_blocks_all_cells(self):
        f=SemanticFixture(two_series=True);f.full("A",admit=True);v,_,_=f.decoded()
        self.assertEqual(v["rows"][0]["status"],"OBSERVED_ELIGIBLE")
        f.discover("B");f.capture("B",fail=True);v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_HELD_CONFLICT")
        self.assertEqual(len(g[0]["candidates"]),2)
        for row in v["rows"]:self.assert_held_row(row,"HELD_CONFLICT")
        # Original immutable independently pinned prefix still returns its own
        # previously observed role view, never amended by later candidate.

    def test_stage1b_equal_bytes_aliases_dedup_and_earliest_eligible_capture(self):
        f=SemanticFixture();f.full("A",raw="FX-REPORT-SAME",admit=True);f.full("B",raw="FX-REPORT-SAME",admit=True)
        v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_RESOLVED");self.assertEqual(len(g[0]["classes"]),1)
        self.assertEqual(len(g[0]["classes"][0]["member_content_shas"]),1)
        self.assertEqual(v["rows"][0]["candidate_id"],f.records["A"]["candidate"])
        self.assertEqual(v["rows"][0]["value_decimal"],"1.2")

    def test_stage1b_same_byte_cell_disagreement_held_not_global_digest_ban(self):
        f=SemanticFixture(two_series=True);f.full("A","1.2",raw="FX-REPORT-SAME",admit=True)
        f.cell_match("A","3","FX-SERIES-B");f.admit("A","FX-SERIES-B")
        f.full("B","2.2",raw="FX-REPORT-SAME",admit=False)
        v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_RESOLVED")
        self.assert_held_row(v["rows"][0],"HELD_CONFLICT")
        self.assertEqual(v["rows"][1]["status"],"OBSERVED_ELIGIBLE")
        self.assertEqual(v["rows"][1]["value_decimal"],"3")

    def test_stage1b_distinct_bytes_same_prices_without_resolution_conflict(self):
        f=SemanticFixture();f.full("A",admit=True);f.full("B")
        v,g,_=f.decoded();self.assertEqual(len(g[0]["classes"]),2)
        self.assertEqual(g[0]["status"],"REPORT_HELD_CONFLICT")
        self.assert_held_row(v["rows"][0],"HELD_CONFLICT")

    def test_stage1b_supersession_no_predecessor_cell_borrow_sibling_eligible(self):
        f=SemanticFixture(two_series=True);f.full("A",admit=True)
        f.full("B","3","FX-SERIES-B")
        res=f.relation("AB","A","B");f.admit("B","FX-SERIES-B",[res])
        v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_RESOLVED");self.assertEqual(len(g[0]["edges"]),1)
        self.assert_held_row(v["rows"][0],"HELD_UNKNOWN_COVERAGE")
        self.assertEqual(v["rows"][1]["status"],"OBSERVED_ELIGIBLE")
        self.assertEqual(v["rows"][1]["source_sha"],f.records["B"]["sha"])
        self.assertEqual(v["rows"][1]["value_decimal"],"3")

    def test_stage1b_full_equivalence_valid_then_deterministic_earliest_admitted(self):
        f=SemanticFixture();f.full("A");f.full("B")
        res=f.relation("AB","A","B","REVIEWED_EQUIVALENT",["FX-SERIES-A"])
        f.admit("B",resolution_ids=[res]);f.admit("A",resolution_ids=[res])
        v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_RESOLVED");self.assertEqual(len(g[0]["classes"]),1)
        self.assertEqual(len(g[0]["classes"][0]["member_content_shas"]),2)
        self.assertEqual(v["rows"][0]["candidate_id"],f.records["A"]["candidate"])
        self.assertEqual(v["rows"][0]["value_decimal"],"1.2")

    def test_stage1b_incomplete_report_equivalence_is_not_authoritative(self):
        f=SemanticFixture(two_series=True);f.full("A",admit=True);f.full("B")
        f.relation("AB","A","B","REVIEWED_EQUIVALENT",["FX-SERIES-A"])
        v,g,_=f.decoded()
        self.assertIsNone(g[0]["maximal_class_id"])
        for row in v["rows"]:self.assert_held_row(row,"HELD_CONFLICT")

    def test_stage1b_wrong_scope_and_extra_proof_deps_do_not_resolve(self):
        for bad_scope in (True,False):
            f=SemanticFixture();f.full("A",admit=True);f.full("B")
            f.relation("AB","A","B",bad_scope=bad_scope,extra_dep=None if bad_scope else f.matches[("A","FX-SERIES-A")])
            v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_HELD_CONFLICT")
            self.assert_held_row(v["rows"][0],"HELD_CONFLICT")

    def test_stage1b_supersession_fork_join_cycle_hold_entire_report(self):
        for edges in ([( "A","B"),("A","C")],[("A","C"),("B","C")],[("A","B"),("B","C"),("C","A")]):
            with self.subTest(edges=edges):
                f=SemanticFixture()
                for name in "ABC":f.discover(name);f.capture(name)
                for a,b in edges:f.relation(a+b,a,b)
                v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_HELD_CONFLICT")
                self.assertIsNone(g[0]["maximal_class_id"]);self.assert_held_row(v["rows"][0],"HELD_CONFLICT")

    def test_stage1b_exclusion_requires_exact_independent_proof_not_failure(self):
        f=SemanticFixture();f.full("A");f.discover("B");f.capture("B",fail=True)
        res=f.relation("EX","B",kind="RESOLVED_NOT_SAME_LOGICAL_KEY");f.admit("A",resolution_ids=[res])
        v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_RESOLVED")
        self.assertTrue(next(x for x in g[0]["candidates"] if x["candidate_id"]==f.records["B"]["candidate"])["excluded"])
        self.assertEqual(v["rows"][0]["status"],"OBSERVED_ELIGIBLE")

    def test_stage1b_later_content_not_hidden_by_old_null_exclusion(self):
        f=SemanticFixture();f.full("A");f.discover("B");f.capture("B",fail=True)
        res=f.relation("EX","B",kind="RESOLVED_NOT_SAME_LOGICAL_KEY");f.admit("A",resolution_ids=[res])
        f.capture("B")
        v,g,_=f.decoded();self.assertIsNone(g[0]["maximal_class_id"])
        self.assert_held_row(v["rows"][0],"HELD_CONFLICT")

    def test_stage1b_admission_must_bind_exact_asof_resolution_set(self):
        f=SemanticFixture();f.full("A",admit=True);f.full("B","2")
        f.relation("AB","A","B");f.admit("B") # missing relevant accepted graph resolution
        v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_RESOLVED")
        self.assert_held_row(v["rows"][0],"HELD_SOURCE_OR_IDENTITY")

    def test_stage1b_admission_wrong_authority_structural_hold(self):
        f=SemanticFixture();f.full("A");f.admit("A",bad_authority=True)
        self.hold("AUTHORITY_MISMATCH",f.source_view)

    def test_stage1b_source_scope_or_locator_or_raw_token_mismatch_held(self):
        for variant in ("metadata","locator","raw"):
            with self.subTest(variant=variant):
                f=SemanticFixture();f.discover("A");f.capture("A");f.metadata("A",bad=variant=="metadata")
                f.cell_match("A",bad_locator=variant=="locator",raw_mismatch=variant=="raw");f.admit("A")
                v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_RESOLVED")
                self.assert_held_row(v["rows"][0],"HELD_SOURCE_OR_IDENTITY")

    def test_stage1b_explicit_missing_versus_unadmitted_or_unknown(self):
        for value,kind,expected in ((None,"EXPLICIT_NOT_AVAILABLE","NO_OBSERVATION_IN_COMPLETE_SCOPE"),
                              (None,"NOT_LISTED","NO_OBSERVATION_IN_COMPLETE_SCOPE"),
                              (None,"ILLEGIBLE","HELD_UNKNOWN_COVERAGE"),
                              (None,"CONFLICT","HELD_CONFLICT"),
                              ("2","NUMERIC_EXACT","LATE_OR_NOT_ADMITTED")):
            with self.subTest(kind=kind):
                f=SemanticFixture();f.full("A",value,kind=kind)
                v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_RESOLVED");self.assert_held_row(v["rows"][0],expected)

    def test_stage1b_exact_old_prefix_replay_remains_immutable_after_new_visible_competitor(self):
        f=SemanticFixture();f.full("A",admit=True)
        old=f.source_view();packet=wire(f.packet);trust=wire(f.trust);expected=f.expected
        f.discover("B");f.capture("B",fail=True);new,_,_=f.decoded()
        self.assert_held_row(new["rows"][0],"HELD_CONFLICT")
        replay=vr.build_feature_source_view(f.ctx,expected,trust,packet)
        self.assertEqual(replay,old)

    def test_stage1b_label_review_before_exact_target_end_proof_fails_closed(self):
        for purpose in ("FIT_LABEL","OUTCOME_LABEL"):
            f=SemanticFixture(purpose);f.discover("A");f.capture("A");f.metadata("A")
            f.cell_match("A","2.1",before_end=True)
            self.hold("CHRONOLOGY_INVALID",f.source_view)

    def test_stage1b_late_same_byte_contradiction_invalidates_prior_full_equivalence(self):
        f=SemanticFixture();f.full("A");f.full("B")
        res=f.relation("AB","A","B","REVIEWED_EQUIVALENT",["FX-SERIES-A"]);f.admit("A",resolution_ids=[res])
        v,g,_=f.decoded();self.assertEqual(v["rows"][0]["status"],"OBSERVED_ELIGIBLE")
        f.cell_match("A","2.2")
        v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_HELD_CONFLICT")
        self.assert_held_row(v["rows"][0],"HELD_CONFLICT")

    def test_stage1b_uncertain_capture_brackets_not_promoted_to_numeric_source(self):
        # Two earlier Stage1A OBSERVE-only cases remain valid envelope
        # diagnostics, never establish a positive semantic source capture.
        for start,obslo,obshi in (({"lo":99,"nominal":99,"hi":99},99,100),
                                  ({"lo":100,"nominal":100,"hi":102},101,102)):
            f=SemanticFixture();f.tick=90;rec=f.discover("A")
            raw="FX-REPORT-UNCERTAIN";sha=hashlib.sha256(raw.encode()).hexdigest();oid="FX-REPORT-UNCERTAIN"
            f.objects_append(oid,"REPORT",f.access,raw,None)
            obs=point(obslo,obshi);p={"candidate_id":rec["candidate"],"report_key_id":f.report,
                "attempt_id":"FX-ATTEMPT-UNCERTAIN","result":"COMPLETE_SUCCESS",
                "object_id":oid,"content_sha":sha,"length_bytes":len(raw),"complete_observation":obs}
            old=f.event("CAPTURE_ATTEMPT",p,"COLLECTOR","NONE",[rec["discovery"]],(start["lo"],104,105,106))
            row=f.entries[-1];env=f.packet["open_envelopes"][-1]
            row["header"]["times"]["start"]=start
            eid=digest({"header":row["header"],"payload":p});row["event_id"]=env["event_id"]=eid
            f.actors[-1]["event_id"]=eid;f.clocks[-1]["event_id"]=eid;f.clocks[-1]["times"]=row["header"]["times"]
            f.readbacks.append({"object_id":oid,"content_sha":sha,"length_bytes":len(raw),
                "candidate_id":rec["candidate"],"report_key_id":f.report,"capture_event_id":eid,
                "independently_verified":True,"complete_observation":obs,"verifier_actor_id":"FX-PREFIX_VERIFIER"})
            f.tick=107
            snap=f.ev("SNAPSHOT_HELD",{"candidate_id":rec["candidate"],"report_key_id":f.report,
                "content_sha":sha,"object_id":oid,"capture_event_id":eid},"COLLECTOR",[eid])
            rec.update({"sha":sha,"snapshot":snap,"capture":eid,"object_id":oid})
            f.metadata("A");f.cell_match("A");f.admit("A");f.finalize()
            self.assertFalse(f.call().observation_eligibility_established)
            v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_HELD_UNKNOWN")
            self.assert_held_row(v["rows"][0],"HELD_UNKNOWN_COVERAGE")

    def test_stage1b_opaque_capture_or_resolution_never_infers_eligible_raw_or_authority(self):
        f=PacketFixture(discovery=True,capture=True)
        f.entries[-1]["projection"]="OPAQUE";f.packet["open_envelopes"]=f.packet["open_envelopes"][:-1]
        f.permits=[x for x in f.permits if x["kind"]!="REPORT"];f.packet["objects"]=[x for x in f.packet["objects"] if x["object_id"]!="FX-REPORT-OBJECT"]
        f.finalize()
        out=vr.build_feature_source_view(f.ctx,f.expected,wire(f.trust),wire(f.packet));self.assert_held_row(json.loads(out.view_bytes)["rows"][0],"HELD_UNKNOWN_COVERAGE")
        f=SemanticFixture();f.full("A",admit=True);f.full("B")
        res=f.relation("AB","B","A")
        f.entries[-1]["projection"]="OPAQUE";f.packet["open_envelopes"]=f.packet["open_envelopes"][:-1]
        v,g,_=f.decoded();self.assertIsNone(g[0]["maximal_class_id"])
        self.assert_held_row(v["rows"][0],"HELD_CONFLICT")

    @staticmethod
    def _opaque_suffix(f, start):
        ids={e["event_id"] for e in f.entries[start:]}
        for e in f.entries[start:]:e["projection"]="OPAQUE"
        f.packet["open_envelopes"]=[e for e in f.packet["open_envelopes"] if e["event_id"] not in ids]
        f.finalize()

    def _opaque_late_cell(self,purpose):
        f=SemanticFixture(purpose);f.full("A",admit=True)
        old=f.source_view();packet=wire(f.packet);trust=wire(f.trust);expected=f.expected
        start=len(f.entries);f.cell_match("A","2.2")
        v,_,_=f.decoded();self.assert_held_row(v["rows"][0],"HELD_CONFLICT",purpose!="FEATURE")
        self._opaque_suffix(f,start);v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_HELD_UNKNOWN")
        self.assert_held_row(v["rows"][0],"HELD_UNKNOWN_COVERAGE",purpose!="FEATURE")
        self.assertNotIn(b"2.2",wire(f.packet));self.assertNotIn(b"2.2",wire(f.trust))
        fn={"FEATURE":vr.build_feature_source_view,"FIT_LABEL":vr.build_fit_label_source_view,
            "OUTCOME_LABEL":vr.build_outcome_label_source_view}[purpose]
        self.assertEqual(fn(f.ctx,expected,trust,packet),old)

    def test_stage1b_r11_opaque_late_feature_conflict_and_exact_old_replay(self):
        self._opaque_late_cell("FEATURE")

    def test_stage1b_r11_opaque_late_fit_conflict_and_exact_old_replay(self):
        self._opaque_late_cell("FIT_LABEL")

    def test_stage1b_r11_opaque_late_outcome_conflict_and_exact_old_replay(self):
        self._opaque_late_cell("OUTCOME_LABEL")

    def test_stage1b_r11_opaque_late_metadata_inconsistency(self):
        f=SemanticFixture();f.full("A",admit=True);start=len(f.entries);f.metadata("A",bad=True)
        v,_,_=f.decoded();self.assert_held_row(v["rows"][0],"HELD_SOURCE_OR_IDENTITY")
        self._opaque_suffix(f,start);v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_HELD_UNKNOWN")
        self.assert_held_row(v["rows"][0],"HELD_UNKNOWN_COVERAGE")

    def test_stage1b_r11_opaque_earliest_admission_cannot_select_later_alias(self):
        f=SemanticFixture();f.full("A",raw="FX-REPORT-SAME");f.full("B",raw="FX-REPORT-SAME",admit=True)
        start=len(f.entries);f.admit("A");v,_,_=f.decoded()
        self.assertEqual(v["rows"][0]["candidate_id"],f.records["A"]["candidate"])
        self._opaque_suffix(f,start);v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_HELD_UNKNOWN")
        self.assert_held_row(v["rows"][0],"HELD_UNKNOWN_COVERAGE")

    def test_stage1b_r11_opaque_capture_must_name_exact_one_discovery(self):
        for variant in ("correct","missing","wrong_type","extra"):
            with self.subTest(variant=variant):
                f=SemanticFixture();r=f.full("A",admit=True);start=len(f.entries)
                deps={"correct":[r["discovery"]],"missing":[],"wrong_type":[r["capture"]],
                      "extra":[r["discovery"],r["capture"]]}[variant]
                p={"candidate_id":r["candidate"],"report_key_id":f.report,
                    "attempt_id":"FX-LATE-ATTEMPT","result":"TRANSPORT_FAILURE",
                    "object_id":None,"content_sha":None,"length_bytes":None,"complete_observation":None}
                f.ev("CAPTURE_ATTEMPT",p,"COLLECTOR",deps);self._opaque_suffix(f,start)
                self.assertFalse(f.call().observation_eligibility_established)
                if variant=="correct":
                    v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_HELD_UNKNOWN")
                    self.assert_held_row(v["rows"][0],"HELD_UNKNOWN_COVERAGE")
                else:self.hold("DEPENDENCY_INVALID",f.source_view)

    def test_stage1b_r11_opaque_late_full_equivalence_conflict_holds_both_cells(self):
        f=SemanticFixture(two_series=True)
        f.authority_obj["grid"]["origins"][0]["O"]=140
        f.ctx=root_context(f.authority_obj,repin_independent_fixture(f.authority_obj))
        f.authority_sha=f.ctx.expected_root_sha;f.C=140;f.finalize()
        f.full("A","1.2");f.cell_match("A","3","FX-SERIES-B")
        f.full("B","1.2");f.cell_match("B","3","FX-SERIES-B")
        res=f.relation("AB","A","B","REVIEWED_EQUIVALENT",["FX-SERIES-A","FX-SERIES-B"])
        f.admit("A",resolution_ids=[res]);f.admit("A","FX-SERIES-B",resolution_ids=[res])
        v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_RESOLVED")
        self.assertTrue(all(r["is_observed"] for r in v["rows"]))
        start=len(f.entries);f.cell_match("A","2.2")
        v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_HELD_CONFLICT")
        for row in v["rows"]:self.assert_held_row(row,"HELD_CONFLICT")
        self._opaque_suffix(f,start);v,g,_=f.decoded()
        self.assertEqual(g[0]["status"],"REPORT_HELD_UNKNOWN")
        for row in v["rows"]:self.assert_held_row(row,"HELD_UNKNOWN_COVERAGE")

    def test_stage1b_r11_opaque_unrelated_fit_report_does_not_poison_feature(self):
        fit=SemanticFixture("FIT_LABEL");fit.full("F","2.345",admit=True);fit.finalize()
        f=SemanticFixture();f.full("A","1.2",admit=True);f.finalize()
        self.assertEqual(f.authority_sha,fit.authority_sha);self.assertNotEqual(f.report,fit.report)
        self.assertLess(fit.C,f.C)
        feature_open=copy.deepcopy(f.packet["open_envelopes"]);f.entries=copy.deepcopy(fit.entries)
        for row in f.entries:row["projection"]="OPAQUE"
        f.actors=copy.deepcopy(fit.actors);f.clocks=copy.deepcopy(fit.clocks);f.packet["open_envelopes"]=[]
        mapping={}
        def remap(o):
            if isinstance(o,str):return mapping.get(o,o)
            if isinstance(o,list):return [remap(x) for x in o]
            if isinstance(o,dict):return {k:remap(v) for k,v in o.items()}
            return o
        for env in feature_open:
            h=env["header"];p=remap(env["payload"])
            times=tuple(h["times"][k]["lo"] for k in ("start","complete","seal","anchor_observed"))
            new_id=f.event(h["event_type"],p,h["actor_role"],h["wire_role"],
                           [mapping[x["event_id"]] for x in h["dependency_refs"]],times)
            mapping[env["event_id"]]=new_id
        f.readbacks=remap(f.readbacks);f.finalize()
        self.assertNotIn(b"2.345",wire(f.packet));self.assertNotIn(b"2.345",wire(f.trust))
        view=f.source_view();row=json.loads(view.view_bytes)["rows"][0]
        self.assertEqual(row["status"],"OBSERVED_ELIGIBLE");self.assertEqual(row["value_decimal"],"1.2")
        self.assertNotIn(b"2.345",view.view_bytes);self.assertNotIn(b"actual_decimal",view.view_bytes)
        self.assertNotIn(b"FX-CANDIDATE-F",view.graph_bytes)

    def test_stage1b_r11_same_report_opaque_opposite_role_does_not_supply_label(self):
        # Historical report input was reviewed earlier in another role, before
        # label target-end proof. Only metadata and later FIT label are opened.
        f=SemanticFixture("FIT_LABEL");f.discover("A");f.capture("A");f.metadata("A")
        start=len(f.entries);f.purpose,f.tag,f.role="FEATURE","FEATURE","FEATURE"
        f.cell_match("A","2.345");f.admit("A")
        f.purpose,f.tag,f.role="FIT_LABEL","FIT","TARGET_LABEL"
        self._opaque_suffix(f,start)
        f.cell_match("A","1.2");f.admit("A");v,g,_=f.decoded()
        self.assertNotIn(b"2.345",wire(f.packet));self.assertNotIn(b"2.345",wire(f.trust))
        self.assertEqual(g[0]["status"],"REPORT_RESOLVED")
        self.assertEqual(v["rows"][0]["status"],"OBSERVED_ELIGIBLE")
        self.assertEqual(v["rows"][0]["actual_decimal"],"1.2")
        self.assertNotIn("value_decimal",v["rows"][0])

    def test_stage1b_r11_relevant_opaque_proof_review_cannot_be_ignored(self):
        f=SemanticFixture();f.full("A",admit=True);start=len(f.entries)
        r=f.records["A"]
        # Hidden exclusion proof could change latest report authority; its
        # one direct discovery and an exact snapshot are visible header refs.
        proof="FX-PROOF-PENDING"
        f.objects_append(proof,"PROOF","METADATA","FX-PROOF-PENDING-BYTES",None)
        assertion={"assertion_kind":"RESOLVED_NOT_SAME_LOGICAL_KEY","relation_id":"FX-RELATION-PENDING",
                   "left_candidate_id":r["candidate"],"left_content_sha":r["sha"],
                   "right_candidate_id":None,"right_content_sha":None,"report_key_id":f.report,
                   "scope_series_ids":f.report_scope["expected_series_ids"],"proof_object_id":proof,
                   "proof_sha":hashlib.sha256(b"FX-PROOF-PENDING-BYTES").hexdigest(),"equivalence_pairs":[]}
        f.ev("REPORT_PROOF_REVIEW",{"assertion":assertion,"slot":"A","verdict":"ACCEPT"},
             "PROOF_A",[r["discovery"],r["snapshot"]]);self._opaque_suffix(f,start)
        v,g,_=f.decoded();self.assertEqual(g[0]["status"],"REPORT_HELD_UNKNOWN")
        self.assert_held_row(v["rows"][0],"HELD_UNKNOWN_COVERAGE")



# Stage1C: separately pinned synthetic issue fixtures. No OUTCOME packet is
# constructed by these tests; K inputs are metadata-only.
class _Stage1CTraceRole(SemanticFixture):
    TRACE = {
        "FEATURE":[(100,100,101,102),(103,104,105,106),(106,106,107,108),(108,109,110,111),
                   (108,109,110,111),(111,111,112,113),(113,114,115,116),(113,114,115,116),
                   (116,116,117,118),(118,119,120,121)],
        "FIT_LABEL":[(32,32,33,34),(34,35,36,37),(37,37,38,39),(39,40,41,42),
                     (39,40,41,42),(42,42,43,44),(54,55,56,57),(54,55,56,57),
                     (57,58,59,60),(60,61,62,63)]
    }

    def ev(self, tag, p, actor, deps=(), role="NONE", at=None):
        i=len(self.entries);trace=self.TRACE[self.purpose];times=trace[i]
        if tag=="CAPTURE_ATTEMPT" and p["result"]=="COMPLETE_SUCCESS":
            p["complete_observation"].update(point(times[0],times[1]))
        self.tick=trace[i+1][0] if i+1<len(trace) else times[-1]+1
        return self.event(tag,p,actor,role,deps,times)


class _Stage1COlderOnly(SemanticFixture):
    """Explicit closure for an observed older day and empty origin day."""
    def finalize(self):
        super().finalize()
        if hasattr(self,"extra_empty_scope"):
            c=self.trust["closure"]
            c["candidate_sets"].append({"report_key_id":self.extra_empty_scope,"candidate_ids":[]})
            c["candidate_sets"].sort(key=lambda a:a["report_key_id"])
            c["expected_report_key_ids"]=sorted((self.report,self.extra_empty_scope))
            c["collector_inventory_sha"]=digest(c["candidate_sets"])
            self.expected=digest(self.trust)


def _stage1c_key(x, horizon, lead, days, origin="FX-ORIGIN-A"):
    k=copy.deepcopy(x["grid"]["keys"][0])
    k["key"].update({"origin_id":origin,"horizon":horizon,"lead":lead,
                    "window":{"days":days,"onset":days[0]*50,"end_exclusive":(days[-1]+1)*50}})
    k.update({"label_scope_id":"FX-LABEL-"+horizon+"-"+origin,
              "label_cutoff_L":(days[-1]+1)*50+20})
    k["key_id"]=digest(k["key"])
    return k


def _stage1c_scope(x, day):
    for s in x["grid"]["report_scopes"]:
        if s["key"]["printed_day"]==day:return s
    s=copy.deepcopy(x["grid"]["report_scopes"][0]);s["key"]["printed_day"]=day
    s["report_key_id"]=digest(s["key"]);x["grid"]["report_scopes"].append(s)
    x["grid"]["report_scopes"].sort(key=lambda r:r["report_key_id"])
    return s


def _stage1c_variant(horizon="FX_DAILY", mixed=False, fit=True, midnight=False,
                     old_only=False, two_origins=False):
    x=auth_objects();g=x["grid"];o=g["origins"][0]
    if horizon!="FX_DAILY":
        days,lead={"FX_WEEKLY_D1_D7":(list(range(3,10)),7),
                   "FX_MONTHLY_D1_D30":(list(range(3,33)),30),
                   "FX_MONTHLY_D0_D29":(list(range(2,32)),29)}[horizon]
        g["keys"]=[_stage1c_key(x,horizon,lead,days)]
    if mixed:
        g["keys"].append(_stage1c_key(x,"FX_MONTHLY_D0_D29",29,list(range(2,32))))
    if not fit:
        o["F"]=None;x["fixture_precommit"]["fit_scopes"]=[]
    if midnight:o["O"]=100
    if old_only:
        o["history_start_day"]=1;_stage1c_scope(x,1)
    o["expected_key_ids"]=sorted(r["key_id"] for r in g["keys"])
    if two_origins:
        assert horizon=="FX_DAILY" and not mixed and not fit
        b=copy.deepcopy(o);b["origin_id"]="FX-ORIGIN-B"
        k=_stage1c_key(x,"FX_DAILY",1,[3],origin=b["origin_id"])
        b["expected_key_ids"]=[k["key_id"]];g["origins"].append(b);g["keys"].append(k)
    g["keys"].sort(key=lambda r:r["key_id"]);g["expected_key_count"]=len(g["keys"])
    used_days={day for r in g["keys"] for day in r["key"]["window"]["days"]}
    for origin in g["origins"]:used_days.update(range(origin["history_start_day"],origin["origin_day"]+1))
    for fs in x["fixture_precommit"]["fit_scopes"]:
        used_days.update(c["printed_day"] for c in fs["allowed_cells"])
    for day in sorted(used_days):_stage1c_scope(x,day)
    g["report_scopes"]=[r for r in g["report_scopes"] if r["key"]["printed_day"] in used_days]
    return x


class _Stage1CIssueFixture:
    def __init__(self, *, missed=False, horizon="FX_DAILY", mixed=False, fit=True, midnight=False,
                 old_only=False, empty_feature=False, known=False, two_origins=False,
                 attempt_inclusive=False, optional_extra=False):
        self.x=_stage1c_variant(horizon,mixed,fit,midnight,old_only,two_origins)
        self.g=self.x["grid"];self.a=self.x["fixture_authority"]
        self.o=self.g["origins"][0];self.oid=self.o["origin_id"];self.study=self.a["study_id"]
        self.ctx=root_context(self.x,repin_independent_fixture(self.x))
        self.authority=self.ctx.expected_root_sha;self.grid_sha=digest(self.g)
        self.views=[];self.features=();self.fits=();self.knowledge=()
        self.ledger={"schema":"FX-ISSUE-LEDGER-1.1","namespace":"FX_ONLY","study_id":self.study,
                     "authority_sha":self.authority,"grid_sha":self.grid_sha,"origins":[],"forecast_rows":[]}
        self.trust={"schema":"FX-ISSUE-TRUST-1.1","authority_sha":self.authority,"grid_sha":self.grid_sha,
                    "issue_ledger_sha":"0"*64,"verified_origin_ids":[],"verified_occurrence_ids":[],
                    "verified_view_seal_shas":[],"verified_model_output_shas":[],"verified_knowledge_sha":[],
                    "verified_terminal_closure_ids":[],"verifier_actor_id":"FX-ISSUE_VERIFIER",
                    "bound_views":[],"same_tick_orders":[],"prediction_manifests":[],
                    "knowledge_certificates":[],"verified_knowledge_certificate_shas":[]}
        self.occ=None;self.cert=None;self.manifest=None
        if not missed:
            self.features=(self.make_role("FEATURE", empty_feature, old_only),)
            if fit:self.fits=(self.make_role("FIT_LABEL"),)
            self.knowledge=(self.make_k(known),)
            self.view_sha=digest(json.loads(self.features[0][3]))
            fit_sha=digest(json.loads(self.fits[0][3])) if fit else None
            self.km=json.loads(self.knowledge[0][3])
            self.k_sha=digest(self.km)
            self.trust["bound_views"]=sorted(self.views,key=lambda v:v["view_sha"])
            self.occ={"occurrence_id":"FX-ISSUE-A","origin_id":self.oid,"authority_sha":self.authority,
                      "grid_sha":self.grid_sha,"input_view_sha":self.view_sha,"fit_view_sha":fit_sha,
                      "model_fixture_sha":hashlib.sha256(b"FX-MODEL-ONLY-PLACEHOLDER").hexdigest(),
                      "prediction_manifest_sha":"0"*64,"knowledge_decisions_sha":self.k_sha,
                      "source_view_seal":point(131),"source_view_anchor":point(132),
                      "fit_view_seal":point(131) if fit else None,"fit_view_anchor":point(132) if fit else None,
                      "model_seal":point(133),"model_anchor":point(134),"output_seal":point(136),
                      "output_anchor":point(137),"issue_operation_start":point(138),
                      "actual_issue":point(140,141),"issue_complete":point(142),"terminal_seal":point(146),
                      "terminal_anchor":point(147),"knowledge_certificate_sha":"0"*64}
        for o in self.g["origins"]:
            self.ledger["origins"].append({"origin_id":o["origin_id"],"closure_id":"FX-CLOSE-"+o["origin_id"],
              "deadline_proof":point(149),"verifier_actor_id":"FX-TERMINAL_VERIFIER",
              "verified_no_eligible_issue":missed,"occurrence":self.occ})
        for e in self.g["keys"]:
            key=e["key"];p=None
            is_issued=not missed and (key["horizon"]!="FX_MONTHLY_D0_D29" or attempt_inclusive)
            if is_issued:
                days=key["window"]["days"]+([32] if optional_extra else [])
                p=[{"day":day,"kind":"FX_MODEL_POINT","point_decimal":"2.25"} for day in days]
            row={"key_id":e["key_id"],"origin_id":key["origin_id"],"key":copy.deepcopy(key),
                 "status":"FORECAST_ISSUED" if is_issued else "MISSED_ORIGIN",
                 "reason":None if is_issued else "MISSED",
                 "occurrence_id":None if missed else self.occ["occurrence_id"],
                 "input_view_sha":self.occ["input_view_sha"] if is_issued else None,
                 "fit_view_sha":self.occ["fit_view_sha"] if is_issued else None,
                 "model_fixture_sha":self.occ["model_fixture_sha"] if is_issued else None,
                 "knowledge_decisions_sha":self.occ["knowledge_decisions_sha"] if is_issued else None,
                 "prediction_path":p or [],"prediction_path_sha":digest(p) if p else None}
            row["row_digest"]=digest(row);self.ledger["forecast_rows"].append(row)
        self.row=self.ledger["forecast_rows"][0]
        if self.occ is not None:
            self.manifest={"schema":"FX-PREDICTION-MANIFEST-1","study_id":self.study,
              "origin_id":self.oid,"grid_sha":self.grid_sha,"occurrence_id":self.occ["occurrence_id"],
              "issued_rows":[{"key_id":r["key_id"],"row_digest":r["row_digest"]}
                for r in self.ledger["forecast_rows"] if r["status"]=="FORECAST_ISSUED"]}
            self.occ["prediction_manifest_sha"]=digest(self.manifest)
            self.cert={"schema":"FX-ISSUE-KNOWLEDGE-CERTIFICATE-1","certificate_id":"FX-CERT-A",
              "authority_sha":self.authority,"grid_sha":self.grid_sha,"origin_id":self.oid,
              "occurrence_id":self.occ["occurrence_id"],"preissue_register_sha":self.km["register_sha"],
              "preissue_trust_sha":self.km["trust_slice_sha"],"preissue_decisions_sha":self.k_sha,
              "prediction_manifest_sha":self.occ["prediction_manifest_sha"],"planned_issuance_window":point(140,141),
              "actual_issue":point(140,141),"observed_through":point(143),"certificate_seal":point(144),
              "certificate_anchor":point(145),"verifier_actor_id":"FX-KNOWLEDGE_VERIFIER","clock_id":"FX-CLOCK",
              "actual_boundary_proof_id":"FX-ACTUAL-NO-GAP-A",
              "no_intervening_known_or_possible_witness_verified":True,"complete_verified":True}
            self.trust["prediction_manifests"]=[self.manifest];self.trust["knowledge_certificates"]=[self.cert]
        self.reseal_fixture()

    def make_role(self,purpose,empty=False,old_only=False):
        f=_Stage1COlderOnly() if old_only else _Stage1CTraceRole(purpose)
        f.ctx=self.ctx;f.authority_sha=self.authority;f.authority_obj=self.x
        f.C=self.o["O"] if purpose=="FEATURE" else self.o["F"]
        f.report_scope=next(s for s in self.g["report_scopes"] if s["key"]["printed_day"]==f.day)
        if old_only:
            f.extra_empty_scope=f.report;f.day=1;f.tick=60
            f.report_scope=next(s for s in self.g["report_scopes"] if s["key"]["printed_day"]==1)
            f.report=f.report_scope["report_key_id"]
            f.cell={"report_key_id":f.report,"series_id":f.sid,"printed_day":1}
            f.cells_all=[f.cell,{"report_key_id":f.extra_empty_scope,"series_id":f.sid,"printed_day":2}]
        if not empty:f.full("TRACE",admit=True)
        f.finalize()
        prior=f.source_view()
        view=json.loads(prior.view_bytes)
        self.views.append({"view_sha":digest(view),"purpose":purpose,"scope_id":view["scope_id"],
            "C":view["C"],"prefix_digest":view["prefix_digest"],"seal":point(131),"anchor_observed":point(132)})
        return (f.expected,wire(f.trust),wire(f.packet),prior.view_bytes,prior.custody_bytes)

    def make_k(self,known):
        # Exact independently reviewed literal R1.2 vector for the default
        # authority; general synthetic variants use explicit empty inventory.
        name="known_actual_earlier" if known else "bounded_future_possible_metadata"
        v=copy.deepcopy(_ORACLES[name]);a=v["objects"]
        if self.authority==root_context().expected_root_sha:
            reg,tr=a["preissue_register"],a["independent_mock_trust"]
            pin=v["expected_external_mock_trust_sha"];m=wire(a["expected_preissue_decisions"])
            self.asserted_literal_k_sha=v["canonical_sha256"]["expected_preissue_decisions"]
            assert hashlib.sha256(m).hexdigest()==self.asserted_literal_k_sha
        else:
            assert not known
            reg,tr=a["preissue_register"],a["independent_mock_trust"]
            reg["expected_key_ids"]=self.o["expected_key_ids"];reg["witnesses"]=[]
            components={}
            for e in self.g["keys"]:
                if e["key"]["origin_id"]!=self.oid:continue
                sid=e["key"]["series_id"]
                for d in e["key"]["window"]["days"]:
                    rk=next(s["report_key_id"] for s in self.g["report_scopes"] if s["key"]["printed_day"]==d)
                    components[(sid,d,rk)]={"component":{"series_id":sid,"day":d,"report_key_id":rk},
                                         "input_channel_witness_ids":[],"outcome_channel_witness_ids":[]}
            reg["inventory"]=[components[k] for k in sorted(components)]
            tr.update({"authority_sha":self.authority,"register_sha":digest(reg),"inventory_sha":digest(reg["inventory"]),
                       "all_witness_ids":[],"witness_proof_shas":[],"witness_proofs":[]})
            pin=digest(tr)
            m=vr.check_preissue_knowledge(self.ctx,pin,wire(tr),wire(reg))
        return (pin,wire(tr),wire(reg),m)

    def reseal_fixture(self, *, rows=True, manifest=True, cert=True, pins=True):
        """Test-only independent hypothetical pinning. Not an action in API4."""
        if rows:
            for r in self.ledger["forecast_rows"]:
                r["row_digest"]=digest({k:v for k,v in r.items() if k!="row_digest"})
        if manifest and self.manifest is not None:
            self.manifest["issued_rows"]=[{"key_id":r["key_id"],"row_digest":r["row_digest"]}
                for r in self.ledger["forecast_rows"] if r["status"]=="FORECAST_ISSUED"]
            self.occ["prediction_manifest_sha"]=digest(self.manifest)
            if cert:self.cert["prediction_manifest_sha"]=self.occ["prediction_manifest_sha"]
        if cert and self.cert is not None:self.occ["knowledge_certificate_sha"]=digest(self.cert)
        if pins:
            os=self.ledger["origins"];issued=[r for r in self.ledger["forecast_rows"] if r["status"]=="FORECAST_ISSUED"]
            self.trust.update({"verified_origin_ids":sorted(c["origin_id"] for c in os),
              "verified_occurrence_ids":sorted(c["occurrence"]["occurrence_id"] for c in os if c["occurrence"]),
              "verified_view_seal_shas":sorted(digest(b) for b in self.trust["bound_views"]),
              "verified_model_output_shas":sorted({r[k] for r in issued for k in ("model_fixture_sha","prediction_path_sha")}),
              "verified_knowledge_sha":sorted({r["knowledge_decisions_sha"] for r in issued}),
              "verified_terminal_closure_ids":sorted(c["closure_id"] for c in os),
              "verified_knowledge_certificate_shas":sorted(digest(c) for c in self.trust["knowledge_certificates"])})
        self.trust["issue_ledger_sha"]=digest(self.ledger)
        self.expected=digest(self.trust)

    def call(self, *, trust=None, ledger=None, expected=None, features=None, fits=None, knowledge=None):
        return vr.validate_fictional_issues(self.ctx,self.expected if expected is None else expected,
            wire(self.trust) if trust is None else trust,wire(self.ledger) if ledger is None else ledger,
            self.features if features is None else features,self.fits if fits is None else fits,
            self.knowledge if knowledge is None else knowledge)


class IssueStage1CTests(ReceiptTest):
    def test_constructive_trace_and_literal_pre_k_issue_commitment(self):
        f=_Stage1CIssueFixture();out=f.call()
        self.assertEqual(out.status,"FICTIONAL_ISSUE_COMMITMENTS_ONLY")
        self.assertEqual(out.issue_ledger_bytes,wire(f.ledger));self.assertEqual(out.issue_trust_bytes,wire(f.trust))
        self.assertEqual(out.issue_trust_sha,f.expected);self.assertEqual(out.authority_sha,f.authority)
        for record,last in ((f.features[0],121),(f.fits[0],63)):
            self.assertEqual(json.loads(record[2])["index"]["entries"][-1]["header"]["times"]["anchor_observed"],point(last))
        self.assertEqual(f.k_sha,f.asserted_literal_k_sha)
        self.assertNotIn(b"knowledge_certificate_sha",wire(f.row))
        self.assertNotIn(b"actual_issue",f.knowledge[0][3])

    def test_all_missed_two_origin_no_view_no_k_no_model(self):
        f=_Stage1CIssueFixture(missed=True,fit=False,two_origins=True);out=f.call()
        self.assertEqual(len(json.loads(out.issue_ledger_bytes)["forecast_rows"]),2)
        self.assertEqual(f.trust["verified_occurrence_ids"],[]);self.assertEqual(f.features,())
        self.assertEqual(f.trust["verified_knowledge_certificate_shas"],[])
        self.assertEqual(f.trust["verified_model_output_shas"],[])

    def test_no_fit_authority_positive(self):
        f=_Stage1CIssueFixture(fit=False);self.assertIsNone(f.occ["fit_view_sha"]);f.call()

    def test_weekly_and_future_monthly_exact_distinct_paths(self):
        for kind,days in (("FX_WEEKLY_D1_D7",list(range(3,10))),("FX_MONTHLY_D1_D30",list(range(3,33)))):
            f=_Stage1CIssueFixture(horizon=kind);f.call()
            self.assertEqual([p["day"] for p in f.row["prediction_path"]],days)

    def test_mixed_issued_held_inclusive_key_no_relabel(self):
        f=_Stage1CIssueFixture(mixed=True);f.call()
        inc=next(r for r in f.ledger["forecast_rows"] if r["key"]["horizon"]=="FX_MONTHLY_D0_D29")
        self.assertEqual(inc["status"],"MISSED_ORIGIN");self.assertEqual(inc["prediction_path"],[])
        inc["occurrence_id"]=None;f.reseal_fixture();f.call()

    def test_inclusive_cannot_issue_even_genuine_p0_or_optional_plus30(self):
        for optional in (False,True):
            f=_Stage1CIssueFixture(horizon="FX_MONTHLY_D0_D29",attempt_inclusive=True,optional_extra=optional)
            self.hold("CHRONOLOGY_INVALID",f.call)

    def test_origin_anchor_not_shifted_or_filled(self):
        for kwargs in ({"empty_feature":True},{"old_only":True,"midnight":True}):
            f=_Stage1CIssueFixture(**kwargs)
            rows=json.loads(f.features[0][3])["rows"]
            self.assertEqual(rows[-1]["cell"]["printed_day"],2)
            self.assertFalse(rows[-1]["is_observed"])
            if kwargs.get("old_only"):self.assertTrue(rows[0]["is_observed"])
            self.hold("GRID_INTEGRITY_HOLD",f.call)

    def test_known_pre_k_not_issued(self):
        f=_Stage1CIssueFixture(known=True);self.assertEqual(f.km["key_decisions"][0]["decision"],"KNOWN_TARGET_HELD")
        self.hold("GRID_INTEGRITY_HOLD",f.call)

    def test_changed_trust_and_ledger_pins_not_self_authorizing(self):
        f=_Stage1CIssueFixture()
        f.trust["verifier_actor_id"]="FX-TERMINAL_VERIFIER"
        self.hold("AUTHORITY_MISMATCH",f.call)
        f=_Stage1CIssueFixture();f.ledger["forecast_rows"]=[]
        self.hold("HASH_MISMATCH",f.call)

    def test_wrong_issue_authority_roles_and_clock(self):
        for obj,field,value in (("trust","verifier_actor_id","FX-TERMINAL_VERIFIER"),
          ("closure","verifier_actor_id","FX-ISSUE_VERIFIER"),("occ","authority_sha","a"*64),
          ("ledger","grid_sha","a"*64),("cert","clock_id","FX-WRONG-CLOCK"),("cert","verifier_actor_id","FX-ISSUE_VERIFIER")):
            f=_Stage1CIssueFixture();target=f.ledger["origins"][0] if obj=="closure" else getattr(f,obj)
            target[field]=value;f.reseal_fixture()
            self.hold("AUTHORITY_MISMATCH",f.call)

    def test_exact_grid_missing_extra_duplicate_transplant(self):
        f=_Stage1CIssueFixture();f.ledger["forecast_rows"]=[];f.reseal_fixture(manifest=False,pins=False)
        self.hold("GRID_INTEGRITY_HOLD",f.call)
        f=_Stage1CIssueFixture();f.ledger["forecast_rows"]=[f.row,f.row];f.reseal_fixture()
        self.hold("SCHEMA_MISMATCH",f.call)
        f=_Stage1CIssueFixture();f.row["key_id"]="a"*64;f.reseal_fixture()
        self.hold("GRID_INTEGRITY_HOLD",f.call)
        f=_Stage1CIssueFixture();f.row["key"]["series_id"]="FX-OTHER";f.reseal_fixture()
        self.hold("GRID_INTEGRITY_HOLD",f.call)

    def test_all_missed_requires_after_deadline_and_null_occurrence(self):
        f=_Stage1CIssueFixture(missed=True);f.ledger["origins"][0]["deadline_proof"]=point(148);f.reseal_fixture()
        self.hold("CHRONOLOGY_INVALID",f.call)
        f=_Stage1CIssueFixture(missed=True);f.ledger["origins"][0]["verified_no_eligible_issue"]=False;f.reseal_fixture()
        self.hold("GRID_INTEGRITY_HOLD",f.call)
        f=_Stage1CIssueFixture();f.ledger["origins"][0]["verified_no_eligible_issue"]=True;f.reseal_fixture()
        self.hold("GRID_INTEGRITY_HOLD",f.call)

    def test_held_rows_cannot_smuggle_numbers_or_pointers(self):
        for field,value in (("reason",None),("model_fixture_sha","a"*64),("occurrence_id","FX-OTHER"),
           ("prediction_path",[{"day":3,"kind":"FX_MODEL_POINT","point_decimal":"1"}])):
            f=_Stage1CIssueFixture(missed=True);f.row[field]=value;f.reseal_fixture()
            self.hold("GRID_INTEGRITY_HOLD",f.call)

    def test_model_and_output_allowlist_exact_no_extra_or_missing(self):
        for field in ("verified_model_output_shas","verified_knowledge_sha","verified_view_seal_shas",
                      "verified_knowledge_certificate_shas","verified_occurrence_ids"):
            for extra in (False,True):
                f=_Stage1CIssueFixture()
                f.trust[field]=sorted(f.trust[field]+(["FX-EXTRA"] if field=="verified_occurrence_ids" else ["a"*64])) if extra else []
                f.reseal_fixture(pins=False)
                self.hold("ALLOWLIST_MISMATCH",f.call)

    def test_all_missed_dummy_bindings_and_unused_evidence_rejected(self):
        valid=_Stage1CIssueFixture();f=_Stage1CIssueFixture(missed=True)
        f.trust["bound_views"]=[copy.deepcopy(valid.views[0])];f.reseal_fixture()
        self.hold("ALLOWLIST_MISMATCH",f.call)
        f=_Stage1CIssueFixture(missed=True);self.hold("ALLOWLIST_MISMATCH",f.call,features=valid.features)
        f=_Stage1CIssueFixture(missed=True);f.trust["prediction_manifests"]=[valid.manifest];f.reseal_fixture()
        self.hold("ALLOWLIST_MISMATCH",f.call)

    def test_prior_role_custody_pin_and_exact_replay(self):
        f=_Stage1CIssueFixture();e=f.features[0]
        self.hold("ALLOWLIST_MISMATCH",f.call,features=())
        self.hold("SCHEMA_MISMATCH",f.call,features=f.fits)
        c=json.loads(e[4]);c["raw_packet_sha"]="b"*64
        self.hold("HASH_MISMATCH",f.call,features=(e[:4]+(wire(c),),))
        self.hold("AUTHORITY_MISMATCH",f.call,features=(("a"*64,)+e[1:],))
        f.trust["bound_views"][next(i for i,b in enumerate(f.trust["bound_views"]) if b["purpose"]=="FEATURE")]["scope_id"]="FX-WRONG"
        f.reseal_fixture();self.hold("ROLE_ACCESS_DENIED",f.call)

    def test_forged_prior_role_view_cannot_satisfy_replay(self):
        f=_Stage1CIssueFixture();e=f.features[0];changed=json.loads(e[3])
        changed["rows"][0]["value_decimal"]=changed["rows"][0]["observed_price_decimal"]="9"
        h=digest(changed);b=next(b for b in f.trust["bound_views"] if b["purpose"]=="FEATURE");b["view_sha"]=h
        f.trust["bound_views"].sort(key=lambda b:b["view_sha"])
        c=json.loads(e[4]);c["view_sha"]=h
        f.features=(e[:3]+(wire(changed),wire(c)),);f.occ["input_view_sha"]=f.row["input_view_sha"]=h
        f.reseal_fixture();self.hold("HASH_MISMATCH",f.call)

    def test_wrong_fit_role_and_null_fit_without_authority(self):
        f=_Stage1CIssueFixture();f.occ["fit_view_sha"]=f.row["fit_view_sha"]=None;f.reseal_fixture()
        self.hold("ROLE_ACCESS_DENIED",f.call)
        f=_Stage1CIssueFixture(fit=False);f.occ["fit_view_sha"]=f.row["fit_view_sha"]="a"*64;f.reseal_fixture()
        self.hold("ROLE_ACCESS_DENIED",f.call)
        f=_Stage1CIssueFixture();self.hold("SCHEMA_MISMATCH",f.call,fits=f.features)

    def test_no_extra_outcome_outer_schema_or_wrong_types_enter_issue(self):
        f=_Stage1CIssueFixture();e=f.features[0];p=json.loads(e[2]);p["schema"]="FX-OUTCOME-LABEL-PACKET-1"
        self.hold("HASH_MISMATCH",f.call,features=((e[0],e[1],wire(p),e[3],e[4]),))
        c=json.loads(e[4]);c.update(raw_packet_sha=hashlib.sha256(wire(p)).hexdigest(),raw_packet_bytes=len(wire(p)))
        self.hold("SCHEMA_MISMATCH",f.call,features=((e[0],e[1],wire(p),e[3],wire(c)),))
        self.hold("ALLOWLIST_MISMATCH",f.call,knowledge=[])
        self.hold("SCHEMA_MISMATCH",f.call,features=(object(),))

    def test_actual_pre_k_replay_not_forged_decision_or_wrong_pin(self):
        f=_Stage1CIssueFixture();e=f.knowledge[0]
        self.hold("ALLOWLIST_MISMATCH",f.call,knowledge=())
        self.hold("AUTHORITY_MISMATCH",f.call,knowledge=(("a"*64,)+e[1:],))
        f=_Stage1CIssueFixture(known=True);e=f.knowledge[0];m=json.loads(e[3])
        m["key_decisions"][0].update(decision="CLEAR_BOUNDED",reason=None)
        h=digest(m);f.knowledge=(e[:3]+(wire(m),),)
        f.occ["knowledge_decisions_sha"]=f.row["knowledge_decisions_sha"]=f.cert["preissue_decisions_sha"]=h
        f.reseal_fixture();self.hold("HASH_MISMATCH",f.call)

    def test_prediction_manifest_must_pin_row_and_path_exactly(self):
        f=_Stage1CIssueFixture();f.row["prediction_path"][0]["point_decimal"]="8";f.reseal_fixture()
        self.hold("HASH_MISMATCH",f.call)
        f=_Stage1CIssueFixture();f.row["prediction_path"][0]["point_decimal"]="8"
        f.row["prediction_path_sha"]=digest(f.row["prediction_path"])
        f.reseal_fixture(manifest=False);self.hold("HASH_MISMATCH",f.call)
        f=_Stage1CIssueFixture();f.manifest["occurrence_id"]="FX-OTHER";f.reseal_fixture()
        self.hold("HASH_MISMATCH",f.call)

    def test_path_missing_extra_wrong_day_and_wrong_kind_rejected(self):
        for kind,mutate,reason in (
          ("FX_WEEKLY_D1_D7",lambda p:p.pop(),"GRID_INTEGRITY_HOLD"),
          ("FX_MONTHLY_D1_D30",lambda p:p.insert(0,{"day":2,"kind":"FX_MODEL_POINT","point_decimal":"1"}),"GRID_INTEGRITY_HOLD"),
          ("FX_DAILY",lambda p:p[0].update(day=4),"GRID_INTEGRITY_HOLD"),
          ("FX_DAILY",lambda p:p.append(copy.deepcopy(p[0])),"SCHEMA_MISMATCH"),
          ("FX_DAILY",lambda p:p[0].update(kind="OBSERVED"),"SCHEMA_MISMATCH"),
          ("FX_DAILY",lambda p:p[0].update(point_decimal="0"),"SCHEMA_MISMATCH")):
            f=_Stage1CIssueFixture(horizon=kind);mutate(f.row["prediction_path"])
            f.row["prediction_path_sha"]=digest(f.row["prediction_path"]);f.reseal_fixture()
            self.hold(reason,f.call)

    def test_pre_issue_chronology_and_exact_same_tick_exception(self):
        f=_Stage1CIssueFixture();f.occ["model_seal"]=point(132);f.reseal_fixture()
        self.hold("CHRONOLOGY_INVALID",f.call)
        f.trust["same_tick_orders"]=[{"occurrence_id":"FX-ISSUE-A","predecessor_stage":stage,
            "successor_stage":"MODEL","same_tick":132,"verified":True} for stage in ("FEATURE_VIEW","FIT_VIEW")]
        f.reseal_fixture();f.call()
        f.trust["same_tick_orders"][0]["same_tick"]=131;f.reseal_fixture()
        self.hold("CHRONOLOGY_INVALID",f.call)
        f=_Stage1CIssueFixture();f.trust["same_tick_orders"]=[{"occurrence_id":"FX-ISSUE-A",
            "predecessor_stage":"FEATURE_VIEW","successor_stage":"MODEL","same_tick":132,"verified":True}]
        f.reseal_fixture();self.hold("CHRONOLOGY_INVALID",f.call)

    def test_dependency_late_overlap_k_strict_and_actual_deadlines(self):
        for field,value in (("model_anchor",point(137)),("output_anchor",point(139)),
                            ("actual_issue",point(129)),("actual_issue",point(149)),
                            ("terminal_seal",point(149)),("output_seal",point(135)),
                            ("issue_operation_start",point(139,141)),("issue_complete",point(140)),
                            ("terminal_anchor",point(149)),("source_view_seal",point(129))):
            f=_Stage1CIssueFixture();f.occ[field]=value
            if field=="actual_issue":f.cert["actual_issue"]=value
            f.reseal_fixture();self.hold("CHRONOLOGY_INVALID",f.call)

    def test_no_gap_certificate_required_and_exact_bindings(self):
        f=_Stage1CIssueFixture();f.trust["knowledge_certificates"]=[];f.reseal_fixture()
        self.hold("ALLOWLIST_MISMATCH",f.call)
        for field,value,reason in (
            ("no_intervening_known_or_possible_witness_verified",False,"SCHEMA_MISMATCH"),
            ("complete_verified",False,"SCHEMA_MISMATCH"),
            ("origin_id","FX-OTHER","AUTHORITY_MISMATCH"),
            ("occurrence_id","FX-OTHER","ALLOWLIST_MISMATCH"),
            ("preissue_register_sha","a"*64,"HASH_MISMATCH"),
            ("preissue_trust_sha","a"*64,"HASH_MISMATCH"),
            ("preissue_decisions_sha","a"*64,"HASH_MISMATCH")):
            f=_Stage1CIssueFixture();f.cert[field]=value;f.reseal_fixture()
            self.hold(reason,f.call)

    def test_certificate_chronology_strict_no_actual_outside_window(self):
        for field,value in (("observed_through",point(141)),("certificate_seal",point(143)),
                            ("certificate_anchor",point(144)),("certificate_anchor",point(146)),
                            ("actual_issue",point(140)),("planned_issuance_window",point(141))):
            f=_Stage1CIssueFixture();f.cert[field]=value;f.reseal_fixture()
            self.hold("CHRONOLOGY_INVALID",f.call)
        f=_Stage1CIssueFixture();f.occ["actual_issue"]=f.cert["actual_issue"]=point(142)
        f.occ["issue_complete"]=point(143);f.reseal_fixture();self.hold("CHRONOLOGY_INVALID",f.call)

    def test_post_i_certificate_never_replaces_frozen_pre_k(self):
        f=_Stage1CIssueFixture();f.row["knowledge_decisions_sha"]=f.occ["knowledge_certificate_sha"]
        f.reseal_fixture();self.hold("HASH_MISMATCH",f.call)
        f=_Stage1CIssueFixture();f.row["knowledge_certificate_sha"]=f.occ["knowledge_certificate_sha"]
        f.reseal_fixture();self.hold("SCHEMA_MISMATCH",f.call)
        f=_Stage1CIssueFixture();f.occ["output_seal"]=point(145);f.occ["output_anchor"]=point(146)
        f.reseal_fixture();self.hold("CHRONOLOGY_INVALID",f.call)

    def test_ledger_transport_canonical_semantics_and_duplicate_fields_hold(self):
        f=_Stage1CIssueFixture()
        self.assertEqual(f.call(ledger=json.dumps(f.ledger,indent=2).encode()).issue_ledger_bytes,wire(f.ledger))
        altered=wire(f.ledger).replace(b'"namespace":"FX_ONLY"',b'"namespace":"FX_ONLY","namespace":"FX_ONLY"')
        self.hold("INVALID_JSON",f.call,ledger=altered)



# Stage1D API6: only original PRE and IssueTrust metadata go into freeze K.
# Test construction builds synthetic issue separately; no outcome is passed.
def _stage1d_witness(x, wid, *, day=3, channel="OUTCOME_METADATA",
                      evidence="EXACT_TRUSTED", kind="OBSERVED", availability=None,
                      observation=202, seal=203, anchor=204):
    sid=x["registry"]["entries"][0]["series_id"]
    rk=next(r["report_key_id"] for r in x["grid"]["report_scopes"] if r["key"]["printed_day"]==day)
    core={"witness_id":wid,"channel":channel,"series_id":sid,"component_day":day,
          "report_key_id":rk,"candidate_id":"FX-CANDIDATE-"+wid,"content_sha":None,
          "kind":kind,"evidence":evidence,"availability":availability,
          "witness_event_id":digest({"fixture_metadata_event":wid})}
    proof={"witness_id":wid,"witness_event_id":core["witness_event_id"],
           "verifier_actor_id":"FX-KNOWLEDGE_VERIFIER","clock_id":"FX-CLOCK",
           "evidence_observation":point(observation),"evidence_seal":point(seal),
           "evidence_anchor":point(anchor),"independently_verified":True,
           "exact_witness_core_sha":digest(core)}
    return dict(core,witness_proof_sha=digest(proof)),proof


class _Stage1DFreezeFixture:
    def __init__(self, issue=None, known=False):
        self.issue=issue or _Stage1CIssueFixture(known=known)
        f=self.issue
        # Valid issue checked through API4 separately before passing only
        # price-free metadata (known=True deliberately constructs invalid
        # prior issuance to test rejection).
        if not known:f.call()
        self.issued=next(r for r in f.ledger["forecast_rows"] if r["status"]=="FORECAST_ISSUED")
        self.key=self.issued["key"];self.kid=self.issued["key_id"];self.x=f.x;self.ctx=f.ctx
        key_entry=next(k for k in f.g["keys"] if k["key_id"]==self.kid)
        k=f.knowledge[0];km=json.loads(k[3]);kr=json.loads(k[2]);kt=json.loads(k[1])
        self.old_kd=next(r for r in km["key_decisions"] if r["key_id"]==self.kid)
        self.original=(f.expected,wire(f.trust),*k)
        old_w={w["witness_id"]:w for w in kr["witnesses"]}
        old_p={p["witness_id"]:p for p in kt["witness_proofs"]}
        wanted=self.old_kd["witness_ids"]
        comps=[a["component"] for a in kr["inventory"] if
               a["component"]["series_id"]==self.key["series_id"] and
               a["component"]["day"] in self.key["window"]["days"]]
        self.fr={"schema":"FX-FREEZE-KNOWLEDGE-1.1","namespace":"FX_ONLY","study_id":f.study,
                 "key_id":self.kid,"occurrence_id":f.occ["occurrence_id"],
                 "issue_bracket":copy.deepcopy(f.occ["actual_issue"]),"L":key_entry["label_cutoff_L"],
                 "issued_register_sha":km["register_sha"],
                 "issued_knowledge_decisions_sha":digest(km),
                 "actual_knowledge_certificate_sha":digest(f.cert),
                 "witnesses":[copy.deepcopy(old_w[w]) for w in wanted],
                 "inventory":[{"component":copy.deepcopy(c),"input_channel_witness_ids":[],"outcome_channel_witness_ids":[]}
                              for c in comps]}
        self.ft={"schema":"FX-FREEZE-KNOWLEDGE-TRUST-1.1","authority_sha":f.authority,
                 "register_sha":"0"*64,"key_id":self.kid,"occurrence_id":f.occ["occurrence_id"],
                 "L":self.fr["L"],"issued_register_sha":self.fr["issued_register_sha"],
                 "inventory_sha":"0"*64,"all_witness_ids":[],"witness_proof_shas":[],
                 "closure_evidence_id":"FX-FREEZE-CLOSURE-A","verifier_actor_id":"FX-KNOWLEDGE_VERIFIER",
                 "complete_verified":True,"witness_proofs":[copy.deepcopy(old_p[w]) for w in wanted],
                 "issued_knowledge_decisions_sha":self.fr["issued_knowledge_decisions_sha"],
                 "actual_knowledge_certificate_sha":self.fr["actual_knowledge_certificate_sha"]}
        for w in self.fr["witnesses"]:self.add_inventory(w)
        self.seal_fixture()

    def add_inventory(self,w):
        inv=next(i for i in self.fr["inventory"] if
                 i["component"]=={"series_id":w["series_id"],"day":w["component_day"],
                                   "report_key_id":w["report_key_id"]})
        field="input_channel_witness_ids" if w["channel"]=="INPUT_DISCOVERY" else "outcome_channel_witness_ids"
        inv[field].append(w["witness_id"]);inv[field].sort()

    def add(self,wid,**kw):
        w,p=_stage1d_witness(self.x,wid,**kw)
        self.fr["witnesses"].append(w);self.ft["witness_proofs"].append(p)
        self.add_inventory(w);self.seal_fixture();return w,p

    def seal_fixture(self, *, pins=True):
        """Externally pinned hypothetical fixture variant; no runtime trust generation."""
        self.fr["witnesses"].sort(key=lambda w:w["witness_id"])
        self.ft["witness_proofs"].sort(key=lambda p:p["witness_id"])
        if pins:
            self.ft["all_witness_ids"]=[w["witness_id"] for w in self.fr["witnesses"]]
            self.ft["witness_proof_shas"]=sorted(digest(p) for p in self.ft["witness_proofs"])
            self.ft["inventory_sha"]=digest(self.fr["inventory"])
        self.ft["register_sha"]=digest(self.fr)
        self.expected=digest(self.ft)

    def call(self, *, expected=None, trust=None, register=None, original=None):
        return vr.check_freeze_knowledge(self.ctx,self.expected if expected is None else expected,
            wire(self.ft) if trust is None else trust,wire(self.fr) if register is None else register,
            self.original if original is None else original)

    def prior_issue_variant(self, change, refresh_cert=True):
        it=json.loads(self.original[1]);cert=it["knowledge_certificates"][0]
        change(it,cert,it["prediction_manifests"][0])
        if refresh_cert and it["knowledge_certificates"]:
            it["verified_knowledge_certificate_shas"]=sorted(digest(c) for c in it["knowledge_certificates"])
            self.fr["actual_knowledge_certificate_sha"]=self.ft["actual_knowledge_certificate_sha"]=digest(cert)
        self.original=(digest(it),wire(it),*self.original[2:]);self.seal_fixture()


class FreezeKnowledgeStage1DTests(ReceiptTest):
    def assert_decision(self,f,expected,reason):
        out=f.call();v=json.loads(out)
        self.assertEqual(v["decision"],expected);self.assertEqual(v["reason"],reason)
        self.assertEqual(v["witness_ids"],f.ft["all_witness_ids"])
        self.assertEqual(v["trust_sha"],f.expected);self.assertEqual(v["freeze_register_sha"],digest(f.fr))
        self.assertEqual(v["issued_register_sha"],f.fr["issued_register_sha"])
        self.assertEqual(v["issued_knowledge_decisions_sha"],f.fr["issued_knowledge_decisions_sha"])
        self.assertEqual(v["actual_knowledge_certificate_sha"],f.fr["actual_knowledge_certificate_sha"])
        self.assertEqual(out,wire(v));self.assertNotIn(b"value_decimal",out)
        self.assertNotIn(b"actual_decimal",out);self.assertNotIn(b"prediction_path",out)
        return v

    def test_sc39_original_possible_retained_new_actual_later_clear(self):
        f=_Stage1DFreezeFixture()
        old_issue=(wire(f.issue.trust),wire(f.issue.ledger),f.original)
        prior=self.assert_decision(f,"CLEAR_BOUNDED",None)
        self.assertEqual(prior["witness_ids"],["FX-WITNESS-POSSIBLE"])
        f.add("FX-WITNESS-LATER",availability=point(192))
        out=self.assert_decision(f,"CLEAR_BOUNDED",None)
        self.assertEqual(out["witness_ids"],["FX-WITNESS-LATER","FX-WITNESS-POSSIBLE"])
        self.assertEqual(old_issue,(wire(f.issue.trust),wire(f.issue.ledger),f.original))

    def test_sc22_new_earlier_actual_known_does_not_rewrite_issue(self):
        f=_Stage1DFreezeFixture();issued=f.issue.call()
        f.add("FX-EARLIER",availability=point(130))
        self.assert_decision(f,"KNOWN_TARGET_HELD","KNOWN_TARGET")
        self.assertEqual(issued,f.issue.call())

    def test_new_actual_availability_at_issue_lower_known(self):
        f=_Stage1DFreezeFixture()
        f.add("FX-EARLIER",availability=point(139,140),channel="INPUT_DISCOVERY")
        self.assert_decision(f,"KNOWN_TARGET_HELD","KNOWN_TARGET")

    def test_actual_overlap_possible_and_unresolved_held(self):
        variants=([
            ("EXACT_TRUSTED","OBSERVED",point(140,142)),
            ("BOUNDED_POSSIBLE","PLAUSIBLE_UNRESOLVED",point(139,142)),
            ("UNRESOLVED_POSSIBLE","PLAUSIBLE_UNRESOLVED",None),
            ("UNRESOLVED_POSSIBLE","PLAUSIBLE_UNRESOLVED",point(170)),
        ])
        for e,k,av in variants:
            f=_Stage1DFreezeFixture();f.add("FX-WITNESS-UNCERTAIN",evidence=e,kind=k,availability=av)
            self.assert_decision(f,"ISSUE_TIME_UNCERTAIN","KNOWN_TARGET")

    def test_both_channels_known_precedence_and_all_witnesses_retained(self):
        f=_Stage1DFreezeFixture()
        f.add("FX-WITNESS-A",channel="INPUT_DISCOVERY",availability=point(139,142))
        f.add("FX-WITNESS-B",channel="OUTCOME_METADATA",availability=point(139))
        f.add("FX-WITNESS-C",channel="INPUT_DISCOVERY",availability=point(192))
        self.assert_decision(f,"KNOWN_TARGET_HELD","KNOWN_TARGET")
        self.assertEqual(len(f.ft["all_witness_ids"]),4)

    def test_freeze_rechecks_actual_subinterval_not_planned_upper(self):
        issue=_Stage1CIssueFixture();issue.occ["actual_issue"]=issue.cert["actual_issue"]=point(140)
        issue.reseal_fixture()
        f=_Stage1DFreezeFixture(issue=issue)
        f.add("FX-WITNESS-AFTER-ACTUAL",evidence="BOUNDED_POSSIBLE",kind="PLAUSIBLE_UNRESOLVED",
              availability=point(141))
        self.assert_decision(f,"CLEAR_BOUNDED",None)
        g=_Stage1DFreezeFixture()
        g.add("FX-WITNESS-AT-ACTUAL-UPPER",evidence="BOUNDED_POSSIBLE",kind="PLAUSIBLE_UNRESOLVED",
              availability=point(141))
        self.assert_decision(g,"ISSUE_TIME_UNCERTAIN","KNOWN_TARGET")

    def test_complete_empty_original_and_later_inventory_clear(self):
        f=_Stage1DFreezeFixture(issue=_Stage1CIssueFixture(fit=False))
        self.assertEqual(f.fr["witnesses"],[])
        self.assert_decision(f,"CLEAR_BOUNDED",None)

    def test_weekly_all_components_covered_no_partial_and_known_holds(self):
        f=_Stage1DFreezeFixture(issue=_Stage1CIssueFixture(horizon="FX_WEEKLY_D1_D7"))
        self.assertEqual([i["component"]["day"] for i in f.fr["inventory"]],list(range(3,10)))
        f.add("FX-WEEK-LATE",day=3,availability=point(192))
        f.add("FX-WEEK-KNOWN",day=5,availability=point(130))
        self.assert_decision(f,"KNOWN_TARGET_HELD","KNOWN_TARGET")
        f.fr["inventory"].pop();f.seal_fixture()
        self.hold("PREFIX_INCOMPLETE",f.call)

    def test_original_relevant_missing_changed_core_or_resealed_proof_rejected(self):
        f=_Stage1DFreezeFixture()
        f.fr["witnesses"]=[];f.ft["witness_proofs"]=[]
        for i in f.fr["inventory"]:i["input_channel_witness_ids"]=[]
        f.seal_fixture();self.hold("PREFIX_INCOMPLETE",f.call)
        for field,value in (("availability",point(190)),("candidate_id","FX-CHANGED")):
            f=_Stage1DFreezeFixture();w=f.fr["witnesses"][0];p=f.ft["witness_proofs"][0]
            w[field]=value;p["exact_witness_core_sha"]=digest({k:v for k,v in w.items() if k!="witness_proof_sha"})
            w["witness_proof_sha"]=digest(p);f.seal_fixture()
            self.hold("PREFIX_INCOMPLETE",f.call)
        f=_Stage1DFreezeFixture();w=f.fr["witnesses"][0];p=f.ft["witness_proofs"][0]
        p["evidence_anchor"]=point(126);w["witness_proof_sha"]=digest(p);f.seal_fixture()
        self.hold("PREFIX_INCOMPLETE",f.call)

    def test_original_irrelevant_witness_not_copied_or_recycled_into_key(self):
        issue=_Stage1CIssueFixture(mixed=True)
        old=issue.knowledge[0];kr=json.loads(old[2]);kt=json.loads(old[1])
        w,p=_stage1d_witness(issue.x,"FX-OTHER-DAY",day=4,channel="INPUT_DISCOVERY",
              evidence="BOUNDED_POSSIBLE",kind="PLAUSIBLE_UNRESOLVED",availability=point(151,155),
              observation=123,seal=124,anchor=125)
        kr["witnesses"]=[w];next(i for i in kr["inventory"] if i["component"]["day"]==4)["input_channel_witness_ids"]=[w["witness_id"]]
        kt.update(register_sha=digest(kr),inventory_sha=digest(kr["inventory"]),
                  all_witness_ids=[w["witness_id"]],witness_proof_shas=[digest(p)],witness_proofs=[p])
        pin=digest(kt);manifest=vr.check_preissue_knowledge(issue.ctx,pin,wire(kt),wire(kr))
        issue.knowledge=((pin,wire(kt),wire(kr),manifest),)
        h=hashlib.sha256(manifest).hexdigest()
        issue.occ["knowledge_decisions_sha"]=h
        next(r for r in issue.ledger["forecast_rows"] if r["status"]=="FORECAST_ISSUED")["knowledge_decisions_sha"]=h
        issue.cert.update(preissue_register_sha=digest(kr),preissue_trust_sha=pin,preissue_decisions_sha=h)
        issue.reseal_fixture();f=_Stage1DFreezeFixture(issue=issue)
        self.assertEqual(f.fr["witnesses"],[]);self.assert_decision(f,"CLEAR_BOUNDED",None)
        f.add("FX-OTHER-DAY",availability=point(192))
        self.hold("ROLE_ACCESS_DENIED",f.call)

    def test_new_witness_proof_core_and_hash_exact(self):
        for field,value in (("candidate_id","FX-CHANGED"),("content_sha","a"*64),("witness_event_id","b"*64)):
            f=_Stage1DFreezeFixture();w,p=f.add("FX-NEW",availability=point(192))
            w[field]=value;f.seal_fixture()
            self.hold("HASH_MISMATCH",f.call)
        f=_Stage1DFreezeFixture();w,p=f.add("FX-NEW",availability=point(192))
        p["witness_id"]="FX-OTHER";f.seal_fixture()
        self.hold("PREFIX_INCOMPLETE",f.call)

    def test_witness_proof_scope_clock_actor_binding_and_channels(self):
        for field,value in (("clock_id","FX-WRONG"),("verifier_actor_id","FX-TERMINAL_VERIFIER")):
            f=_Stage1DFreezeFixture();w,p=f.add("FX-NEW",availability=point(192))
            p[field]=value;w["witness_proof_sha"]=digest(p);f.seal_fixture()
            self.hold("AUTHORITY_MISMATCH",f.call)
        f=_Stage1DFreezeFixture();w,p=f.add("FX-NEW",availability=point(192))
        inv=f.fr["inventory"][0];inv["outcome_channel_witness_ids"]=[];inv["input_channel_witness_ids"].append(w["witness_id"]);inv["input_channel_witness_ids"].sort()
        f.seal_fixture();self.hold("ROLE_ACCESS_DENIED",f.call)
        f=_Stage1DFreezeFixture();w,p=f.add("FX-NEW",availability=point(192))
        w["report_key_id"]="a"*64;p["exact_witness_core_sha"]=digest({k:v for k,v in w.items() if k!="witness_proof_sha"})
        w["witness_proof_sha"]=digest(p);f.seal_fixture();self.hold("ROLE_ACCESS_DENIED",f.call)

    def test_no_future_actual_presealed_or_late_or_reversed_external_proof(self):
        for kw in ({"availability":point(202)},{"availability":point(210)},
                   {"availability":point(192),"seal":202},
                   {"availability":point(192),"anchor":203},
                   {"availability":point(192),"anchor":220},
                   {"availability":point(192),"observation":220,"seal":221,"anchor":222},
                   {"availability":point(190,198)}):
            f=_Stage1DFreezeFixture();f.add("FX-NEW",**kw)
            self.hold("CHRONOLOGY_INVALID",f.call)

    def test_possible_bound_not_fabricated_actual_and_unverified_none(self):
        for e,k,av in (("EXACT_TRUSTED","PLAUSIBLE_UNRESOLVED",point(192)),
                       ("BOUNDED_POSSIBLE","OBSERVED",point(192)),
                       ("EXACT_TRUSTED","OBSERVED",None),
                       ("BOUNDED_POSSIBLE","PLAUSIBLE_UNRESOLVED",None),
                       ("NONE","PLAUSIBLE_UNRESOLVED",None)):
            f=_Stage1DFreezeFixture();f.add("FX-NEW",evidence=e,kind=k,availability=av)
            self.hold("SCHEMA_MISMATCH",f.call)
        f=_Stage1DFreezeFixture();f.add("FX-NEW",evidence="BOUNDED_POSSIBLE",
             kind="PLAUSIBLE_UNRESOLVED",availability=point(230,234))
        self.assert_decision(f,"CLEAR_BOUNDED",None)

    def test_exact_inventory_no_duplicate_unbound_or_missing_witness(self):
        f=_Stage1DFreezeFixture();f.add("FX-NEW",availability=point(192))
        f.fr["inventory"][0]["outcome_channel_witness_ids"]=[];f.seal_fixture()
        self.hold("PREFIX_INCOMPLETE",f.call)
        f=_Stage1DFreezeFixture();f.fr["inventory"][0]["outcome_channel_witness_ids"]=["FX-NOT-THERE"]
        f.seal_fixture();self.hold("PREFIX_INCOMPLETE",f.call)
        f=_Stage1DFreezeFixture();f.fr["inventory"][0]["outcome_channel_witness_ids"]=["FX-WITNESS-POSSIBLE"]
        f.seal_fixture();self.hold("PREFIX_INCOMPLETE",f.call)
        f=_Stage1DFreezeFixture();f.ft["all_witness_ids"]=[];f.seal_fixture(pins=False)
        self.hold("PREFIX_INCOMPLETE",f.call)

    def test_trust_external_pin_independent_role_and_exact_register(self):
        f=_Stage1DFreezeFixture();self.hold("AUTHORITY_MISMATCH",f.call,expected="a"*64)
        f=_Stage1DFreezeFixture();f.ft["verifier_actor_id"]="FX-ISSUE_VERIFIER";f.seal_fixture()
        self.hold("AUTHORITY_MISMATCH",f.call)
        f=_Stage1DFreezeFixture();f.ft["register_sha"]="a"*64
        self.hold("HASH_MISMATCH",f.call,expected=digest(f.ft))
        f=_Stage1DFreezeFixture();f.ft["complete_verified"]=False;f.seal_fixture()
        self.hold("SCHEMA_MISMATCH",f.call)

    def test_prior_issue_trust_and_pre_k_pins_cannot_be_self_selected_or_transplanted(self):
        f=_Stage1DFreezeFixture();old=f.original
        self.hold("AUTHORITY_MISMATCH",f.call,original=("a"*64,*old[1:]))
        self.hold("AUTHORITY_MISMATCH",f.call,original=(*old[:2],"a"*64,*old[3:]))
        f=_Stage1DFreezeFixture();f.prior_issue_variant(lambda it,c,m:it.update(verifier_actor_id="FX-TERMINAL_VERIFIER"))
        self.hold("AUTHORITY_MISMATCH",f.call)
        f=_Stage1DFreezeFixture();f.prior_issue_variant(lambda it,c,m:c.update(preissue_register_sha="b"*64))
        self.hold("HASH_MISMATCH",f.call)
        f=_Stage1DFreezeFixture();f.prior_issue_variant(lambda it,c,m:c.update(clock_id="FX-WRONG"))
        self.hold("AUTHORITY_MISMATCH",f.call)

    def test_all_missed_or_unissued_key_never_manufactures_freeze_k(self):
        f=_Stage1DFreezeFixture();missed=_Stage1CIssueFixture(missed=True);missed.call()
        self.hold("GRID_INTEGRITY_HOLD",f.call,original=(missed.expected,wire(missed.trust),*f.original[2:]))
        f=_Stage1DFreezeFixture(issue=_Stage1CIssueFixture(mixed=True))
        held=next(r for r in f.issue.ledger["forecast_rows"] if r["status"]!="FORECAST_ISSUED")
        key=next(k for k in f.issue.g["keys"] if k["key_id"]==held["key_id"])
        f.fr["key_id"]=f.ft["key_id"]=held["key_id"];f.fr["L"]=f.ft["L"]=key["label_cutoff_L"]
        f.seal_fixture();self.hold("GRID_INTEGRITY_HOLD",f.call)

    def test_prior_known_pre_gate_not_redeemed_by_later_clear_certificate(self):
        f=_Stage1DFreezeFixture(known=True)
        self.hold("GRID_INTEGRITY_HOLD",f.call)

    def test_certificate_manifest_and_exact_actual_bracket_bindings(self):
        f=_Stage1DFreezeFixture();f.fr["issue_bracket"]=point(140);f.seal_fixture()
        self.hold("CHRONOLOGY_INVALID",f.call)
        f=_Stage1DFreezeFixture();f.prior_issue_variant(lambda it,c,m:c.update(prediction_manifest_sha="a"*64))
        self.hold("HASH_MISMATCH",f.call)
        f=_Stage1DFreezeFixture();f.prior_issue_variant(lambda it,c,m:c.update(actual_issue=point(142)))
        self.hold("CHRONOLOGY_INVALID",f.call)
        f=_Stage1DFreezeFixture();f.prior_issue_variant(lambda it,c,m:c.update(observed_through=point(141)))
        self.hold("CHRONOLOGY_INVALID",f.call)
        f=_Stage1DFreezeFixture();f.prior_issue_variant(lambda it,c,m:c.update(certificate_anchor=point(148)))
        self.hold("CHRONOLOGY_INVALID",f.call)
        f=_Stage1DFreezeFixture();f.prior_issue_variant(lambda it,c,m:c.update(no_intervening_known_or_possible_witness_verified=False))
        self.hold("SCHEMA_MISMATCH",f.call)

    def test_transplanted_key_L_occurrence_and_original_digest_reject(self):
        for field,value,reason in (("key_id","a"*64,"GRID_INTEGRITY_HOLD"),("L",221,"ROLE_ACCESS_DENIED"),
          ("occurrence_id","FX-OTHER","GRID_INTEGRITY_HOLD"),("issued_register_sha","a"*64,"HASH_MISMATCH"),
          ("issued_knowledge_decisions_sha","a"*64,"HASH_MISMATCH"),("actual_knowledge_certificate_sha","a"*64,"HASH_MISMATCH")):
            f=_Stage1DFreezeFixture();f.fr[field]=f.ft[field]=value;f.seal_fixture()
            self.hold(reason,f.call)

    def test_no_actual_or_prediction_numeric_payload_or_result_instance_in_api6(self):
        f=_Stage1DFreezeFixture();f.fr["actual_decimal"]="1";f.seal_fixture()
        self.hold("SCHEMA_MISMATCH",f.call)
        f=_Stage1DFreezeFixture();old=f.original
        self.hold("SCHEMA_MISMATCH",f.call,original=f.issue.call())
        km=json.loads(old[-1]);km["prediction_path"]=[]
        self.hold("SCHEMA_MISMATCH",f.call,original=(*old[:-1],wire(km)))
        class Trap:
            accessed=False
            def __bytes__(self):self.accessed=True;raise AssertionError
            def read(self):self.accessed=True;raise AssertionError
        trap=Trap();self.hold("SCHEMA_MISMATCH",f.call,original=(*old[:-1],trap))
        self.assertFalse(trap.accessed)

    def test_canonical_semantic_transport_and_duplicate_member_rejection(self):
        f=_Stage1DFreezeFixture();out=f.call()
        self.assertEqual(f.call(trust=json.dumps(f.ft,indent=1).encode(),
                                register=json.dumps(f.fr,indent=1).encode()),out)
        bad=wire(f.fr).replace(b'"namespace":"FX_ONLY"',b'"namespace":"FX_ONLY","namespace":"FX_ONLY"')
        self.hold("INVALID_JSON",f.call,register=bad)

# Stage1D API7 — independent synthetic fixture constructors, never real data or authority.
class _Stage1DOutcomeBatch(SemanticFixture):
    def finalize(self):
        super().finalize()
        if hasattr(self,'scope_inventory'):
            c=self.trust['closure'];c['candidate_sets']=sorted(self.scope_inventory,key=lambda x:x['report_key_id'])
            c['expected_report_key_ids']=[x['report_key_id'] for x in c['candidate_sets']]
            c['collector_inventory_sha']=digest(c['candidate_sets']);self.expected=digest(self.trust)


class _Stage1DTerminalFixture:
    """Construct separate, externally pinned hypothetical roles and terminal ledgers.

    Each ordered spec is (origin letter, lead, forecast issued?, source observed?, late-known K?, vintage offset).
    A/B/C default same target with independently exact equivalent admitted source;
    D separately missing later target avoids manufacturing same-target agreement.
    """
    def __init__(self,specs=None, *, same_scope=False, max_canonical=1048576, multi_horizon=None):
        self.specs=specs or [('A',1,True,True,False,0),('B',1,True,True,True,0),
                            ('C',1,False,True,False,0),('D',2,False,False,False,0)]
        self.x=_stage1c_variant(fit=False);x=self.x;g=x['grid'];baseo=copy.deepcopy(g['origins'][0]);g['keys']=[];g['origins']=[]
        self.ident={};self.spec_for={};self.sources={};self.frozen={};self.feature_records=[];self.k_records=[]
        for letter,lead,is_issued,observed,known,offset in self.specs:
            oid='FX-ORIGIN-'+letter
            kind=multi_horizon if multi_horizon is not None else 'FX_DAILY';days=list(range(3,3+lead)) if multi_horizon else [2+lead]
            k=_stage1c_key(auth_objects(),kind,lead,days,origin=oid);k['label_scope_id']='FX-LABEL-'+letter+'-'+str(lead)
            if same_scope:k['label_scope_id']='FX-LABEL-SHARED-'+str(lead)
            k['label_cutoff_L']+=offset
            self.ident[(letter,lead)]=k['key_id'];self.spec_for[k['key_id']]=(letter,lead,is_issued,observed,known,offset);g['keys'].append(k)
            for day in days:_stage1c_scope(x,day)
        for letter in sorted({s[0] for s in self.specs}):
            oid='FX-ORIGIN-'+letter;o=copy.deepcopy(baseo);o['origin_id']=oid;o['expected_key_ids']=sorted(k['key_id'] for k in g['keys'] if k['key']['origin_id']==oid);g['origins'].append(o)
        g['keys'].sort(key=lambda k:k['key_id']);g['expected_key_count']=len(g['keys']);self.g=g; self.keys={k['key_id']:k for k in g['keys']};self.origins={o['origin_id']:o for o in g['origins']}
        x['policy']['max_canonical_bytes']=max_canonical
        self.ctx=root_context(x,repin_independent_fixture(x));self.authority=self.ctx.expected_root_sha;self.a=x['fixture_authority'];self.study=self.a['study_id'];self.grid_sha=digest(g)
        self.ledger={'schema':'FX-ISSUE-LEDGER-1.1','namespace':'FX_ONLY','study_id':self.study,'authority_sha':self.authority,'grid_sha':self.grid_sha,'origins':[],'forecast_rows':[]}
        self.trust={'schema':'FX-ISSUE-TRUST-1.1','authority_sha':self.authority,'grid_sha':self.grid_sha,'issue_ledger_sha':'0'*64,'verified_origin_ids':[],'verified_occurrence_ids':[],'verified_view_seal_shas':[],'verified_model_output_shas':[],'verified_knowledge_sha':[],'verified_terminal_closure_ids':[],'verifier_actor_id':'FX-ISSUE_VERIFIER','bound_views':[],'same_tick_orders':[],'prediction_manifests':[],'knowledge_certificates':[],'verified_knowledge_certificate_shas':[]}
        self.occs={};self.certs={};self.manifests={};self.pre_entries={}
        for oid,o in self.origins.items():
            has=any(self.spec_for[k][2] for k in o['expected_key_ids']);occ=None;temp=[]
            if has:
                feature,b=self.make_feature(o);self.feature_records.append(feature);self.trust['bound_views'].append(b)
                kr,kt=copy.deepcopy(_ORACLES['bounded_future_possible_metadata']['objects']['preissue_register']),copy.deepcopy(_ORACLES['bounded_future_possible_metadata']['objects']['independent_mock_trust'])
                inv={}
                for kid in o['expected_key_ids']:
                    for day in self.keys[kid]['key']['window']['days']:
                        sid=self.keys[kid]['key']['series_id'];rk=self.report(day)['report_key_id'];inv[(sid,day,rk)]={'component':{'series_id':sid,'day':day,'report_key_id':rk},'input_channel_witness_ids':[],'outcome_channel_witness_ids':[]}
                kr.update({'origin_id':oid,'expected_key_ids':o['expected_key_ids'],'inventory':[inv[k] for k in sorted(inv)],'witnesses':[]})
                kt.update({'origin_id':oid,'authority_sha':self.authority,'register_sha':digest(kr),'inventory_sha':digest(kr['inventory']),'all_witness_ids':[],'witness_proof_shas':[],'witness_proofs':[]})
                kt['preissue_closure_evidence_id']='FX-PRE-CLOSE-'+oid;pin=digest(kt);km=vr.check_preissue_knowledge(self.ctx,pin,wire(kt),wire(kr));pre=(pin,wire(kt),wire(kr),km)
                self.k_records.append(pre);self.pre_entries[oid]=pre;h=hashlib.sha256(km).hexdigest()
                occ={'occurrence_id':'FX-ISSUE-'+oid,'origin_id':oid,'authority_sha':self.authority,'grid_sha':self.grid_sha,'input_view_sha':b['view_sha'],'fit_view_sha':None,
                     'model_fixture_sha':hashlib.sha256(('FX-MODEL-'+oid).encode()).hexdigest(),'prediction_manifest_sha':'0'*64,'knowledge_decisions_sha':h,
                     'source_view_seal':point(131),'source_view_anchor':point(132),'fit_view_seal':None,'fit_view_anchor':None,'model_seal':point(133),'model_anchor':point(134),
                     'output_seal':point(136),'output_anchor':point(137),'issue_operation_start':point(138),'actual_issue':point(140,141),'issue_complete':point(142),'terminal_seal':point(146),'terminal_anchor':point(147),'knowledge_certificate_sha':'0'*64}
            for k in o['expected_key_ids']:
                key=copy.deepcopy(self.keys[k]['key']);positive=self.spec_for[k][2]
                path=[{'day':d,'kind':'FX_MODEL_POINT','point_decimal':'2.25'} for d in key['window']['days']] if positive else []
                row={'key_id':k,'origin_id':oid,'key':key,'status':'FORECAST_ISSUED' if positive else 'MISSED_ORIGIN','reason':None if positive else 'MISSED',
                     'occurrence_id':None if occ is None else occ['occurrence_id'],'input_view_sha':occ['input_view_sha'] if positive else None,'fit_view_sha':None,
                     'model_fixture_sha':occ['model_fixture_sha'] if positive else None,'knowledge_decisions_sha':occ['knowledge_decisions_sha'] if positive else None,
                     'prediction_path':path,'prediction_path_sha':digest(path) if positive else None}
                row['row_digest']=digest(row);temp.append(row)
            self.ledger['forecast_rows'].extend(temp)
            if has:
                m={'schema':'FX-PREDICTION-MANIFEST-1','study_id':self.study,'origin_id':oid,'grid_sha':self.grid_sha,'occurrence_id':occ['occurrence_id'],
                   'issued_rows':[{'key_id':r['key_id'],'row_digest':r['row_digest']} for r in temp if r['status']=='FORECAST_ISSUED']}
                occ['prediction_manifest_sha']=digest(m);cert={'schema':'FX-ISSUE-KNOWLEDGE-CERTIFICATE-1','certificate_id':'FX-CERT-'+oid,'authority_sha':self.authority,'grid_sha':self.grid_sha,'origin_id':oid,'occurrence_id':occ['occurrence_id'],
                     'preissue_register_sha':digest(kr),'preissue_trust_sha':pin,'preissue_decisions_sha':h,'prediction_manifest_sha':digest(m),'planned_issuance_window':point(140,141),'actual_issue':point(140,141),
                     'observed_through':point(143),'certificate_seal':point(144),'certificate_anchor':point(145),'verifier_actor_id':'FX-KNOWLEDGE_VERIFIER','clock_id':'FX-CLOCK','actual_boundary_proof_id':'FX-ACTUAL-'+oid,
                     'no_intervening_known_or_possible_witness_verified':True,'complete_verified':True}
                occ['knowledge_certificate_sha']=digest(cert);self.certs[oid]=cert;self.manifests[oid]=m;self.trust['prediction_manifests'].append(m);self.trust['knowledge_certificates'].append(cert);self.occs[oid]=occ
            self.ledger['origins'].append({'origin_id':oid,'closure_id':'FX-CLOSE-'+oid,'deadline_proof':point(149),'verifier_actor_id':'FX-TERMINAL_VERIFIER','verified_no_eligible_issue':not has,'occurrence':occ})
        self.ledger['forecast_rows'].sort(key=lambda r:r['key_id']);self.trust['bound_views'].sort(key=lambda r:r['view_sha']);self.trust['prediction_manifests'].sort(key=lambda r:r['origin_id']);self.trust['knowledge_certificates'].sort(key=lambda r:r['occurrence_id'])
        positive=[r for r in self.ledger['forecast_rows'] if r['status']=='FORECAST_ISSUED'];self.trust.update({'verified_origin_ids':sorted(self.origins),'verified_occurrence_ids':sorted(o['occurrence_id'] for o in self.occs.values()),
            'verified_terminal_closure_ids':sorted(c['closure_id'] for c in self.ledger['origins']),'verified_view_seal_shas':sorted(digest(b) for b in self.trust['bound_views']),
            'verified_model_output_shas':sorted({r[p] for r in positive for p in ('model_fixture_sha','prediction_path_sha')}),'verified_knowledge_sha':sorted({r['knowledge_decisions_sha'] for r in positive}),
            'verified_knowledge_certificate_shas':sorted(digest(c) for c in self.trust['knowledge_certificates'])});self.seal_issue()
        vr.validate_fictional_issues(self.ctx,*self.original())
        self.labels={'schema':'FX-LABEL-LEDGER-1','namespace':'FX_ONLY','study_id':self.study,'authority_sha':self.authority,'grid_sha':self.grid_sha,'labels':[]}
        self.labeltrust={'schema':'FX-LABEL-TRUST-1','authority_sha':self.authority,'grid_sha':self.grid_sha,'label_ledger_sha':'0'*64,'verifier_actor_id':'FX-TERMINAL_VERIFIER','verified_label_scope_ids':[],'verified_label_view_shas':[],'verified_label_prefix_shas':[],'verified_knowledge_at_freeze_shas':[],'verified_end_and_closure_key_ids':[],'scope_proofs':[]}
        for kid,key in self.keys.items():
            spec=self.spec_for[kid];sid=key['label_scope_id']
            if sid not in self.sources:self.set_scope(kid,observed=spec[3])
            self.labels['labels'].append(self.make_label(kid,known=spec[4]))
        self.labels['labels'].sort(key=lambda r:r['key_id']);self.seal_label(refresh=True)

    def report(self,day):return next(r for r in self.g['report_scopes'] if r['key']['printed_day']==day)
    def row(self,letter,lead=1):return next(r for r in self.ledger['forecast_rows'] if r['key_id']==self.ident[(letter,lead)])
    def label(self,letter,lead=1):return next(r for r in self.labels['labels'] if r['key_id']==self.ident[(letter,lead)])
    def closure(self,letter):return next(r for r in self.ledger['origins'] if r['origin_id']=='FX-ORIGIN-'+letter)
    def original(self):return (self.issue_pin,wire(self.trust),wire(self.ledger),tuple(self.feature_records),(),tuple(self.k_records))
    def seal_issue(self):self.trust['issue_ledger_sha']=digest(self.ledger);self.issue_pin=digest(self.trust)
    def rebind_frozen_hypothetical(self):
        # Only fixture constructor, never verifier. Bind original full issue
        # bytes/pin for a separately pinned hypothetical malformed sibling.
        self.frozen={k:(pin,tr,rg,(self.issue_pin,wire(self.trust),*pre[2:]),d)
                     for k,(pin,tr,rg,pre,d) in self.frozen.items()}
    def make_feature(self,o):
        f=_Stage1CTraceRole('FEATURE');f.ctx=self.ctx;f.authority_sha=self.authority;f.authority_obj=self.x
        f.origin=o['origin_id'];f.scope=f.origin;f.packet['origin_id']=f.origin;f.phase='FX-PHASE-FEATURE-'+f.origin;f.packet['phase_id']=f.phase;f.C=o['O']
        f.report_scope=self.report(f.day);f.full('TRACE',admit=True);r=f.source_view();v=json.loads(r.view_bytes)
        b={'view_sha':digest(v),'purpose':'FEATURE','scope_id':f.scope,'C':f.C,'prefix_digest':v['prefix_digest'],'seal':point(131),'anchor_observed':point(132)}
        return (f.expected,wire(f.trust),wire(f.packet),r.view_bytes,r.custody_bytes),b
    def set_scope(self,kid,*,observed=True,value='1.2',raw=None,kind=None):
        key=self.keys[kid];sid=key['label_scope_id'];days=key['key']['window']['days']
        f=_Stage1DOutcomeBatch('OUTCOME_LABEL');f.ctx=self.ctx;f.authority_sha=self.authority;f.authority_obj=self.x;f.scope=sid;f.packet['label_scope_id']=sid;f.phase='FX-PHASE-'+sid;f.packet['phase_id']=f.phase;f.C=key['label_cutoff_L'];f.tick=days[0]*50
        cells=[];proofs=[];sets=[]
        for day in days:
            f.day=day;f.tick=max(f.tick,day*50);f.report_scope=self.report(day);f.report=f.report_scope['report_key_id'];f.cell={'report_key_id':f.report,'series_id':f.sid,'printed_day':day};f.cells_all=[f.cell];cells.append(f.cell)
            end=(day+1)*50;f.end_proofs=[{'cell_id':digest(f.cell),'end_tick':end,'proven_end_observation':point(end),'proof_id':'FX-END-'+sid+'-'+str(day),'verifier_actor_id':'FX-TERMINAL_VERIFIER','independently_verified':True,'proof_seal':point(end+1),'proof_anchor':point(end+2),'clock_id':'FX-CLOCK'}];proofs.extend(f.end_proofs)
            f.records={};f.matches={};f.candidates=[]
            name='LABEL-'+str(day)
            if observed:f.full(name,value,raw=raw or ('FX-LABEL-SOURCE-'+str(day)),admit=True)
            elif kind=='late':f.full(name,value,admit=False)
            elif kind=='conflict':f.full('A-'+str(day),value,admit=True);f.discover('B-'+str(day))
            sets.append({'report_key_id':f.report,'candidate_ids':sorted(f.candidates)})
        f.scope_inventory=sets;f.cells_all=cells;f.end_proofs=sorted(proofs,key=lambda p:p['cell_id'])
        r=f.source_view();v=json.loads(r.view_bytes);p={'label_scope_id':sid,'L':f.C,'view_sha':digest(v),'prefix_digest':v['prefix_digest'],'target_end_key_ids':sorted(k['key_id'] for k in self.keys.values() if k['label_scope_id']==sid),'closure_evidence_id':f.trust['closure']['boundary_evidence_id']}
        self.sources[sid]=((f.expected,wire(f.trust),wire(f.packet),r.view_bytes,r.custody_bytes),p,v)
    def make_freeze(self,kid,known=False):
        key=self.keys[kid];oid=key['key']['origin_id'];occ=self.occs[oid];cert=self.certs[oid];pre=self.pre_entries[oid];km=json.loads(pre[3]);kr=json.loads(pre[2]);base_inv=[copy.deepcopy(i) for i in kr['inventory'] if i['component']['day'] in key['key']['window']['days']]
        fr={'schema':'FX-FREEZE-KNOWLEDGE-1.1','namespace':'FX_ONLY','study_id':self.study,'key_id':kid,'occurrence_id':occ['occurrence_id'],'issue_bracket':occ['actual_issue'],'L':key['label_cutoff_L'],'issued_register_sha':km['register_sha'],'issued_knowledge_decisions_sha':digest(km),'actual_knowledge_certificate_sha':digest(cert),'witnesses':[],'inventory':base_inv}
        proofs=[]
        if known:
            day=key['key']['window']['days'][0];w,p=_stage1d_witness(self.x,'FX-LATER-K-'+oid,day=day,availability=point(138));fr['witnesses']=[w];proofs=[p];fr['inventory'][0]['outcome_channel_witness_ids']=[w['witness_id']]
        ft={'schema':'FX-FREEZE-KNOWLEDGE-TRUST-1.1','authority_sha':self.authority,'register_sha':digest(fr),'key_id':kid,'occurrence_id':occ['occurrence_id'],'L':fr['L'],'issued_register_sha':fr['issued_register_sha'],'inventory_sha':digest(fr['inventory']),'all_witness_ids':[w['witness_id'] for w in fr['witnesses']],'witness_proof_shas':sorted(digest(p) for p in proofs),'closure_evidence_id':'FX-K-FREEZE-'+oid,'verifier_actor_id':'FX-KNOWLEDGE_VERIFIER','complete_verified':True,'witness_proofs':proofs,'issued_knowledge_decisions_sha':fr['issued_knowledge_decisions_sha'],'actual_knowledge_certificate_sha':fr['actual_knowledge_certificate_sha']}
        original=(self.issue_pin,wire(self.trust),*pre);pin=digest(ft);d=vr.check_freeze_knowledge(self.ctx,pin,wire(ft),wire(fr),original);self.frozen[kid]=(pin,wire(ft),wire(fr),original,d);return json.loads(d)
    def make_label(self,kid,known=False,*,nullk=False,forced=None):
        key=self.keys[kid];_,p,v=self.sources[key['label_scope_id']];is_issued=self.spec_for[kid][2];d=None if not is_issued or nullk else self.make_freeze(kid,known)
        if nullk:self.frozen.pop(kid,None)
        rr=[r for r in v['rows'] if r['cell']['series_id']==key['key']['series_id'] and r['cell']['printed_day'] in key['key']['window']['days']]
        components=[];status,reason='LABEL_MISSING','MISSING'
        if d is not None and d['decision']!='CLEAR_BOUNDED':status,reason='LABEL_KNOWN_TARGET_HELD','KNOWN_TARGET'
        elif all(r['status']=='OBSERVED_ELIGIBLE' for r in rr):
            if is_issued and nullk:status,reason='LABEL_OTHER_HELD','INCOMPLETE_CLOSURE'
            else:
                status,reason='LABEL_ELIGIBLE',None
                for r in rr:components.append({'component':{'series_id':r['cell']['series_id'],'day':r['cell']['printed_day'],'report_key_id':r['cell']['report_key_id']},'cell_status':r['status'],'source_sha':r['source_sha'],'admission_id':r['admission_id'],'observation_decimal':r['actual_decimal'],'label_view_sha':p['view_sha']})
        if forced is not None:status,reason=forced;components=[]
        row={'key_id':kid,'key':copy.deepcopy(key['key']),'status':status,'reason':reason,'occurrence_id':self.occs[key['key']['origin_id']]['occurrence_id'] if is_issued else None,'label_scope_id':key['label_scope_id'],'label_cutoff_L':key['label_cutoff_L'],'label_vintage_policy':key['label_vintage_policy'],'label_prefix_digest':p['prefix_digest'],'label_view_sha':p['view_sha'],'knowledge_at_freeze_sha':None if d is None else digest(d),'components':components}
        row['row_digest']=digest(row);return row
    def replace_label(self,kid,**kwargs):self.labels['labels']=[self.make_label(kid,**kwargs) if r['key_id']==kid else r for r in self.labels['labels']]
    def seal_label(self,refresh=False,rows=False):
        if rows:
            for r in self.labels['labels']:r['row_digest']=digest({k:v for k,v in r.items() if k!='row_digest'})
        if refresh:
            ps=sorted((v[1] for v in self.sources.values()),key=lambda p:p['label_scope_id'])
            self.labeltrust.update({'scope_proofs':ps,'verified_label_scope_ids':sorted(p['label_scope_id'] for p in ps),'verified_label_view_shas':sorted({p['view_sha'] for p in ps}),'verified_label_prefix_shas':sorted({p['prefix_digest'] for p in ps}),'verified_end_and_closure_key_ids':sorted({k for p in ps for k in p['target_end_key_ids']}),'verified_knowledge_at_freeze_shas':sorted({r['knowledge_at_freeze_sha'] for r in self.labels['labels'] if type(r) is dict and r.get('knowledge_at_freeze_sha')})})
        self.labeltrust['label_ledger_sha']=digest(self.labels);self.label_pin=digest(self.labeltrust)
    def call(self,*,original=None,lt=None,ll=None,lp=None,outcomes=None,freeze=None):
        return json.loads(vr.assemble_terminal_counts(self.ctx,self.original() if original is None else original,self.label_pin if lp is None else lp,
            wire(self.labeltrust) if lt is None else lt,wire(self.labels) if ll is None else ll,
            tuple(v[0] for v in self.sources.values()) if outcomes is None else outcomes,tuple(self.frozen.values()) if freeze is None else freeze))


class TerminalCountsStage1DTests(ReceiptTest):
    def vec(self,v,counts,*,held=None):
        fields=('N_expected','N_forecast_terminal_recorded','N_label_terminal_recorded','N_issued_eligible','N_label_eligible','N_scored','N_unscored')
        self.assertEqual(tuple(v[k] for k in fields),tuple(counts));self.assertIsNone(v['mae']);self.assertIsNone(v['rmse'])
        self.assertEqual(set(v),set(vr._CATALOG['records']['CountResult']['required_fields']))
        if held is None:held=bool(v['missing_forecast_keys'] or v['missing_label_keys'] or v['invalid_expected_keys'] or v['unexpected_forecast_keys'] or v['unexpected_label_keys'] or v['duplicate_forecast_keys'] or v['duplicate_label_keys'] or not v['forecast_ledger_parse_valid'] or not v['label_ledger_parse_valid'])
        if held:self.assertEqual(v['disposition'],'DIAGNOSTIC_GRID_INTEGRITY_HOLD');self.assertEqual(v['cross_tab'],[]);self.assertEqual(v['N_scored'],0);self.assertEqual(v['N_unscored'],v['N_expected'])
        else:
            self.assertEqual(sum(c['count'] for c in v['cross_tab']),v['N_expected']);self.assertTrue(all(c['count']>0 for c in v['cross_tab']))
            self.assertEqual(v['disposition'],'FICTIONAL_CONDITIONAL_INTERSECTION_ONLY' if v['N_scored'] else 'NOT_SCORABLE_NO_ELIGIBLE_INTERSECTION')
        return v
    def mutate_issue(self,f):f.seal_issue();f.rebind_frozen_hypothetical()
    def test_r1_case01_reference(self):
        f=_Stage1DTerminalFixture();v=self.vec(f.call(),(4,4,4,2,2,1,3));self.assertEqual(len(v['cross_tab']),4)
        self.assertEqual([(p['forecast_status'],p['label_status']) for p in v['cross_tab']],[('FORECAST_ISSUED','LABEL_ELIGIBLE'),('FORECAST_ISSUED','LABEL_KNOWN_TARGET_HELD'),('MISSED_ORIGIN','LABEL_ELIGIBLE'),('MISSED_ORIGIN','LABEL_MISSING')])
    def test_r1_case02_missing_missed_row_independent_absence(self):
        f=_Stage1DTerminalFixture();k=f.ident[('D',2)];f.ledger['forecast_rows'].remove(f.row('D',2));self.mutate_issue(f)
        v=self.vec(f.call(),(4,3,4,2,2,0,4));self.assertEqual(v['missing_forecast_keys'],[k]);self.assertNotIn(k,v['invalid_expected_keys'])
    def test_r1_case03_duplicate_missed_row(self):
        f=_Stage1DTerminalFixture();k=f.ident[('C',1)];f.ledger['forecast_rows'].append(copy.deepcopy(f.row('C')));f.ledger['forecast_rows'].sort(key=lambda r:r['key_id']);self.mutate_issue(f)
        v=self.vec(f.call(),(4,3,4,2,2,0,4));self.assertEqual(v['duplicate_forecast_keys'],[k]);self.assertEqual(v['missing_forecast_keys'],[k]);self.assertIn(k,v['invalid_expected_keys'])
    def test_r1_case04_duplicate_label(self):
        f=_Stage1DTerminalFixture();k=f.ident[('A',1)];f.labels['labels'].append(copy.deepcopy(f.label('A')));f.labels['labels'].sort(key=lambda r:r['key_id']);f.seal_label()
        v=self.vec(f.call(),(4,4,3,2,1,0,4));self.assertEqual(v['duplicate_label_keys'],[k]);self.assertEqual(v['missing_label_keys'],[k])
    def test_r1_case05_disjoint_unexpected_and_order_only(self):
        f=_Stage1DTerminalFixture();extra=digest({'FX_EXTRA':1});f.ledger['forecast_rows'].append({'key_id':extra});self.mutate_issue(f)
        v=self.vec(f.call(),(4,4,4,2,2,0,4));self.assertEqual(v['unexpected_forecast_keys'],[extra]);self.assertTrue(v['forecast_ledger_parse_valid'])
        g=_Stage1DTerminalFixture();g.ledger['forecast_rows'].reverse();self.mutate_issue(g);self.vec(g.call(),(4,4,4,2,2,0,4),held=True)
    def test_r1_case06_invalid_issued_row_digest(self):
        f=_Stage1DTerminalFixture();k=f.ident[('A',1)];f.row('A')['row_digest']='0'*64;self.mutate_issue(f)
        v=self.vec(f.call(),(4,3,3,1,1,0,4));self.assertEqual(v['missing_forecast_keys'],[k]);self.assertEqual(v['missing_label_keys'],[k])
    def test_r1_case07_local_certificate_wrong_clock(self):
        f=_Stage1DTerminalFixture();k=f.ident[('B',1)];f.certs['FX-ORIGIN-B']['clock_id']='FX-WRONG-CLOCK';f.occs['FX-ORIGIN-B']['knowledge_certificate_sha']=digest(f.certs['FX-ORIGIN-B']);f.trust['verified_knowledge_certificate_shas']=sorted(digest(c) for c in f.certs.values());self.mutate_issue(f)
        v=self.vec(f.call(),(4,3,3,1,2,0,4));self.assertEqual(v['missing_forecast_keys'],[k]);self.assertEqual(v['missing_label_keys'],[k])
    def test_r1_case08_complete_manifest_vs_held_sibling(self):
        specs=[('A',1,True,True,False,0),('A',2,True,True,False,0),('A',3,False,True,False,0),('B',4,False,True,False,0)]
        f=_Stage1DTerminalFixture(specs);self.vec(f.call(),(4,4,4,2,4,2,2))
        f.ledger['forecast_rows'].remove(f.row('A',3));self.mutate_issue(f)
        self.vec(f.call(),(4,3,4,2,4,0,4));g=_Stage1DTerminalFixture(specs);g.ledger['forecast_rows'].remove(g.row('A',2));self.mutate_issue(g)
        self.vec(g.call(),(4,1,1,0,1,0,4));h=_Stage1DTerminalFixture(specs);h.ledger['forecast_rows'].append(copy.deepcopy(h.row('A',1)));h.ledger['forecast_rows'].sort(key=lambda r:r['key_id']);self.mutate_issue(h)
        self.vec(h.call(),(4,1,1,0,1,0,4))
    def test_r1_case09_collision_no_winner(self):
        f=_Stage1DTerminalFixture();f.closure('B')['closure_id']=f.closure('A')['closure_id'];f.trust['verified_terminal_closure_ids']=sorted({c['closure_id'] for c in f.ledger['origins']});self.mutate_issue(f)
        self.vec(f.call(),(4,2,2,0,1,0,4));g=_Stage1DTerminalFixture();g.closure('B')['occurrence']['occurrence_id']=g.closure('A')['occurrence']['occurrence_id'];self.mutate_issue(g)
        self.vec(g.call(),(4,2,2,0,1,0,4))
        for name in ('certificate_id','actual_boundary_proof_id'):
            h=_Stage1DTerminalFixture();h.certs['FX-ORIGIN-B'][name]=h.certs['FX-ORIGIN-A'][name];h.occs['FX-ORIGIN-B']['knowledge_certificate_sha']=digest(h.certs['FX-ORIGIN-B']);h.trust['verified_knowledge_certificate_shas']=sorted(digest(c) for c in h.certs.values());self.mutate_issue(h);self.vec(h.call(),(4,2,2,0,1,0,4))
    def test_r1_case10_label_raw_invalid(self):
        f=_Stage1DTerminalFixture();v=self.vec(f.call(ll=b'{'),(4,4,0,2,0,0,4));self.assertFalse(v['label_ledger_parse_valid']);self.assertTrue(v['forecast_ledger_parse_valid']);self.assertEqual(v['duplicate_label_keys'],[])
    def test_r1_case11_c3_forecast_raw_invalid(self):
        f=_Stage1DTerminalFixture();a=list(f.original());a[2]=b'{';v=self.vec(f.call(original=tuple(a)),(4,0,0,0,0,0,4));self.assertFalse(v['forecast_ledger_parse_valid']);self.assertTrue(v['label_ledger_parse_valid']);self.assertEqual(v['unexpected_forecast_keys'],[])
    def test_r1_case12_unknown_root_and_old_pin_mutation(self):
        f=_Stage1DTerminalFixture();self.hold('AUTHORITY_MISMATCH',vr.assemble_terminal_counts,object(),f.original(),f.label_pin,wire(f.labeltrust),wire(f.labels),(),())
        a=list(f.original());a[0]='0'*64;v=self.vec(f.call(original=tuple(a)),(4,0,0,0,0,0,4));self.assertTrue(v['forecast_ledger_parse_valid'])
        a=list(f.original());bad=copy.deepcopy(f.ledger);bad['forecast_rows'].pop();a[2]=wire(bad);self.vec(f.call(original=tuple(a)),(4,0,0,0,0,0,4));self.vec(f.call(lp='0'*64),(4,4,0,2,0,0,4))
    def test_r1_case13_parser_vs_safe_individual_schema(self):
        f=_Stage1DTerminalFixture();k=f.ident[('C',1)];f.ledger['forecast_rows']=[{'key_id':k} if r['key_id']==k else r for r in f.ledger['forecast_rows']];self.mutate_issue(f)
        v=self.vec(f.call(),(4,3,4,2,2,0,4));self.assertTrue(v['forecast_ledger_parse_valid']);self.assertIn(k,v['invalid_expected_keys'])
        g=_Stage1DTerminalFixture();g.ledger['forecast_rows'].append({'key_id':'FX-NOT-HASH'});self.mutate_issue(g);v=self.vec(g.call(),(4,4,4,2,2,0,4),held=True);self.assertEqual(v['unexpected_forecast_keys'],[])
        h=_Stage1DTerminalFixture();a=list(h.original());a[2]=wire(h.ledger).replace(b'{',b'{"schema":"DUPLICATE",',1);v=self.vec(h.call(original=tuple(a)),(4,0,0,0,0,0,4));self.assertFalse(v['forecast_ledger_parse_valid'])
    def test_r1_case14_scope_end_prefix_role_and_extra_receipts(self):
        for field,value in [('target_end_key_ids',[]),('L',221),('prefix_digest','1'*64),('view_sha','2'*64)]:
            with self.subTest(field=field):
                f=_Stage1DTerminalFixture();p=next(p for p in f.labeltrust['scope_proofs'] if p['label_scope_id']==f.label('A')['label_scope_id']);p[field]=value;f.seal_label()
                # Empty target_end list is whole trust structural error; bounded
                # well-formed wrong fields are only the affected scope.
                self.vec(f.call(),(4,4,0,2,0,0,4) if field=='target_end_key_ids' else (4,4,3,2,1,0,4))
        f=_Stage1DTerminalFixture();f.labeltrust['verifier_actor_id']='FX-ISSUE_VERIFIER';f.seal_label();self.vec(f.call(),(4,4,0,2,0,0,4))
        g=_Stage1DTerminalFixture();bad=g.sources[g.label('A')['label_scope_id']][0];self.vec(g.call(outcomes=tuple(v[0] for v in g.sources.values())+(bad,)),(4,4,3,2,1,0,4))
    def test_r1_case15_exact_complete_window_components(self):
        for horizon,lead in [('FX_WEEKLY_D1_D7',7),('FX_MONTHLY_D1_D30',30)]:
            f=_Stage1DTerminalFixture([('A',lead,False,True,False,0)],multi_horizon=horizon);self.vec(f.call(),(1,1,1,0,1,0,1));self.assertEqual(len(f.label('A',lead)['components']),lead)
            f.label('A',lead)['components'].pop();f.seal_label(rows=True);self.vec(f.call(),(1,1,0,0,0,0,1))
        for field,value in [('source_sha','f'*64),('admission_id','f'*64),('observation_decimal','9.9'),('label_view_sha','f'*64),('cell_status','HELD_CONFLICT')]:
            f=_Stage1DTerminalFixture();f.label('A')['components'][0][field]=value;f.seal_label(rows=True);self.vec(f.call(),(4,4,3,2,1,0,4))
    def test_r1_case16_b1_conflict_with_missing_sibling_and_vintage(self):
        specs=[('A',1,False,True,False,0),('B',1,False,True,False,0)];f=_Stage1DTerminalFixture(specs);self.vec(f.call(),(2,2,2,0,2,0,2))
        b=f.ident[('B',1)];f.set_scope(b,value='2.2');f.labels['labels'].remove(f.label('B'));f.seal_label(refresh=True);self.vec(f.call(),(2,2,0,0,0,0,2))
        g=_Stage1DTerminalFixture(specs);g.labels['labels'].remove(g.label('B'));g.sources.pop(g.keys[g.ident[('B',1)]]['label_scope_id']);g.seal_label(refresh=True);self.vec(g.call(),(2,2,1,0,1,0,2))
        h=_Stage1DTerminalFixture([specs[0],('B',1,False,True,False,10)]);b=h.ident[('B',1)];h.set_scope(b,value='2.2');h.replace_label(b);h.seal_label(refresh=True);self.vec(h.call(),(2,2,2,0,2,0,2))
    def test_r1_case17_wrong_k_known_and_never_fake(self):
        f=_Stage1DTerminalFixture();f.label('B')['status']='LABEL_ELIGIBLE';f.label('B')['reason']=None;f.seal_label(rows=True);self.vec(f.call(),(4,4,3,2,2,0,4))
        g=_Stage1DTerminalFixture();g.frozen.pop(g.ident[('A',1)]);self.vec(g.call(),(4,4,3,2,1,0,4))
        h=_Stage1DTerminalFixture();h.label('C')['occurrence_id']=h.label('A')['occurrence_id'];h.label('C')['knowledge_at_freeze_sha']=h.label('A')['knowledge_at_freeze_sha'];h.seal_label(rows=True,refresh=True);self.vec(h.call(),(4,4,3,2,1,0,4))
    def test_r1_case18_held_components_or_wrong_context(self):
        f=_Stage1DTerminalFixture();f.label('B')['components']=copy.deepcopy(f.label('A')['components']);f.seal_label(rows=True);self.vec(f.call(),(4,4,3,2,2,0,4))
        g=_Stage1DTerminalFixture();g.label('B')['occurrence_id']=g.label('A')['occurrence_id'];g.seal_label(rows=True);self.vec(g.call(),(4,4,3,2,2,0,4))
    def test_r1_case19_no_opaque_authority_or_role_leak(self):
        class NoTouch:
            def __getattribute__(self,name):raise AssertionError('untrusted object touched')
        f=_Stage1DTerminalFixture();v=self.vec(f.call(original=NoTouch()),(4,0,0,0,0,0,4));self.assertFalse(v['forecast_ledger_parse_valid'])
        a=list(f.original());a[3]=tuple(v[0] for v in f.sources.values()) # role-swapped separately pinned OUTCOME, not FEATURE
        self.vec(f.call(original=tuple(a)),(4,2,2,0,1,0,4))
        g=_Stage1DTerminalFixture();self.vec(g.call(outcomes=NoTouch()),(4,4,0,2,0,0,4))
    def test_r1_case20_all_missed_and_disjoint_intersection(self):
        f=_Stage1DTerminalFixture([('A',1,False,True,False,0),('B',1,False,True,False,0)],same_scope=True);self.vec(f.call(),(2,2,2,0,2,0,2));self.assertFalse(f.frozen or f.feature_records or f.k_records)
        g=_Stage1DTerminalFixture([('A',1,True,False,False,0),('B',2,False,True,False,0)]);self.vec(g.call(),(2,2,2,1,1,0,2))
    def test_r11_a1_positive_reason_forbidden(self):
        f=_Stage1DTerminalFixture();f.label('A')['reason']='OTHER_CONTROLLED';f.seal_label(rows=True);self.vec(f.call(),(4,4,3,2,1,0,4))
    def test_r11_a2_signed_null_no_k_distinct_from_invalid_reference(self):
        f=_Stage1DTerminalFixture();k=f.ident[('A',1)];f.replace_label(k,nullk=True);f.seal_label(refresh=True);self.vec(f.call(),(4,4,4,2,1,0,4))
        g=_Stage1DTerminalFixture([('A',1,True,False,False,10),('B',1,True,True,True,0),('C',1,False,True,False,0),('D',2,False,False,False,0)]);k=g.ident[('A',1)];g.replace_label(k,nullk=True);g.seal_label(refresh=True);self.vec(g.call(),(4,4,4,2,1,0,4))
        h=_Stage1DTerminalFixture();h.label('A')['knowledge_at_freeze_sha']='0'*64;h.seal_label(rows=True,refresh=True);self.vec(h.call(),(4,4,3,2,1,0,4))
        j=_Stage1DTerminalFixture();k=j.ident[('A',1)];j.replace_label(k,nullk=True,forced=('LABEL_MISSING','MISSING'));j.seal_label(refresh=True);self.vec(j.call(),(4,4,3,2,1,0,4))
    def test_r11_a3_known_source_held_and_conservative_status_choices(self):
        specs=[('A',1,True,True,False,0),('B',1,True,False,True,10),('C',1,False,True,False,0),('D',2,False,False,False,0)];f=_Stage1DTerminalFixture(specs);self.vec(f.call(),(4,4,4,2,2,1,3))
        f.label('B')['status']='LABEL_MISSING';f.label('B')['reason']='MISSING';f.seal_label(rows=True);self.vec(f.call(),(4,4,3,2,2,0,4))
        g=_Stage1DTerminalFixture([('A',1,False,False,False,0)]);kid=g.ident[('A',1)];g.set_scope(kid,observed=False,kind='late');g.replace_label(kid,forced=('LABEL_LATE','LATE'));g.seal_label(refresh=True);self.vec(g.call(),(1,1,1,0,0,0,1))
        g.replace_label(kid,forced=('LABEL_NOT_ADMITTED','NO_ADMISSION'));g.seal_label(refresh=True);self.vec(g.call(),(1,1,1,0,0,0,1))
        g.replace_label(kid,forced=('LABEL_WRONG_IDENTITY_OR_STATISTIC','IDENTITY_STATISTIC'));g.seal_label(refresh=True);self.vec(g.call(),(1,1,0,0,0,0,1))
        h=_Stage1DTerminalFixture();r=h.label('B');copyc=copy.deepcopy(h.label('A')['components'][0]);copyc.update({'cell_status':'HELD_UNKNOWN_COVERAGE','source_sha':None,'admission_id':None,'observation_decimal':None});r['components']=[copyc];h.seal_label(rows=True);self.vec(h.call(),(4,4,3,2,2,0,4))
    def test_r11_b2_exact_closure_evidence(self):
        f=_Stage1DTerminalFixture();p=next(p for p in f.labeltrust['scope_proofs'] if p['label_scope_id']==f.label('A')['label_scope_id']);p['closure_evidence_id']='FX-WRONG-CLOSURE';f.seal_label();self.vec(f.call(),(4,4,3,2,1,0,4))
    def test_r11_c1_original_six_field_transport_exactness(self):
        for i in range(6):
            f=_Stage1DTerminalFixture();k=f.ident[('A',1)];pin,tr,rg,prior,d=f.frozen[k];bad=list(prior)
            if i in (0,2):bad[i]='0'*64
            else:bad[i]=json.dumps(json.loads(bad[i]),indent=2).encode()
            f.frozen[k]=(pin,tr,rg,tuple(bad),d);self.vec(f.call(),(4,4,3,2,1,0,4))
    def test_r11_c2_global_issue_trust_extra_does_not_downgrade_k(self):
        f=_Stage1DTerminalFixture();m=copy.deepcopy(f.manifests['FX-ORIGIN-A']);c=copy.deepcopy(f.certs['FX-ORIGIN-A']);m.update({'origin_id':'FX-ORIGIN-X','occurrence_id':'FX-ISSUE-X'});c.update({'origin_id':'FX-ORIGIN-X','occurrence_id':'FX-ISSUE-X','certificate_id':'FX-CERT-X','actual_boundary_proof_id':'FX-BOUNDARY-X','prediction_manifest_sha':digest(m)})
        f.trust['prediction_manifests'].append(m);f.trust['knowledge_certificates'].append(c);f.trust['verified_occurrence_ids'].append('FX-ISSUE-X');f.trust['verified_occurrence_ids'].sort();f.trust['verified_knowledge_certificate_shas'].append(digest(c));f.trust['verified_knowledge_certificate_shas'].sort();self.mutate_issue(f)
        self.vec(f.call(),(4,4,2,2,1,0,4))
    def test_r11_c3_malformed_whole_issue_trust_not_local_subset(self):
        f=_Stage1DTerminalFixture();f.trust['knowledge_certificates'][0].pop('complete_verified');self.mutate_issue(f);v=self.vec(f.call(),(4,0,0,0,0,0,4));self.assertTrue(v['forecast_ledger_parse_valid'])
    def test_r11_c4_narrow_output_policy_not_truncated(self):
        f=_Stage1DTerminalFixture([('A',1,False,False,False,0)],max_canonical=10000)
        f.ledger['forecast_rows']=[{'key_id':digest({'FX':i,'side':'FORECAST'})} for i in range(100)];f.labels['labels']=[{'key_id':digest({'FX':i,'side':'LABEL'})} for i in range(100)]
        self.assertLess(len(wire(f.ledger)),10000);self.assertLess(len(wire(f.labels)),10000);self.mutate_issue(f);f.seal_label(refresh=True)
        self.hold('RESOURCE_LIMIT',f.call)

    def test_adjacent_conflicting_eligibility_or_content_not_just_value(self):
        specs=[('A',1,False,True,False,0),('B',1,False,True,False,0)]
        for kwargs in ({'observed':False},{'raw':'FX-OTHER-SOURCE-SAME-VALUE'}):
            f=_Stage1DTerminalFixture(specs);k=f.ident[('B',1)];f.set_scope(k,**kwargs);f.labels['labels'].remove(f.label('B'));f.seal_label(refresh=True);self.vec(f.call(),(2,2,0,0,0,0,2))
    def test_adjacent_global_extra_k_failure_preserves_signed_null_only(self):
        f=_Stage1DTerminalFixture();k=f.ident[('A',1)];f.replace_label(k,nullk=True);f.seal_label(refresh=True)
        m=copy.deepcopy(f.manifests['FX-ORIGIN-A']);c=copy.deepcopy(f.certs['FX-ORIGIN-A']);m.update({'origin_id':'FX-ORIGIN-X','occurrence_id':'FX-ISSUE-X'});c.update({'origin_id':'FX-ORIGIN-X','occurrence_id':'FX-ISSUE-X','certificate_id':'FX-CERT-X','actual_boundary_proof_id':'FX-BOUNDARY-X','prediction_manifest_sha':digest(m)})
        f.trust['prediction_manifests'].append(m);f.trust['knowledge_certificates'].append(c);f.trust['verified_occurrence_ids'].append('FX-ISSUE-X');f.trust['verified_occurrence_ids'].sort();f.trust['verified_knowledge_certificate_shas'].append(digest(c));f.trust['verified_knowledge_certificate_shas'].sort();self.mutate_issue(f)
        self.vec(f.call(),(4,4,3,2,1,0,4))
    def test_adjacent_extra_unmanifested_issued_claim_and_duplicate_k(self):
        f=_Stage1DTerminalFixture([('A',1,True,True,False,0),('A',2,False,True,False,0),('B',3,False,True,False,0)]);f.row('A',2)['status']='FORECAST_ISSUED';self.mutate_issue(f);self.vec(f.call(),(3,1,1,0,1,0,3))
        g=_Stage1DTerminalFixture();a=g.frozen[g.ident[('A',1)]];self.vec(g.call(freeze=tuple(g.frozen.values())+(a,)),(4,4,3,2,1,0,4))
    def test_adjacent_scope_extra_untrusted_view_cannot_poison_authorized_source(self):
        f=_Stage1DTerminalFixture();e=f.sources[f.label('A')['label_scope_id']][0];v=json.loads(e[3]);v['rows'][0]['actual_decimal']='9.9';forged=(*e[:3],wire(v),e[4]);self.vec(f.call(outcomes=tuple(v[0] for v in f.sources.values())+(forged,)),(4,4,4,2,2,0,4),held=True)
    def test_adjacent_held_conflict_table_no_narrower_claim(self):
        f=_Stage1DTerminalFixture([('A',1,False,False,False,0)]);kid=f.ident[('A',1)];f.set_scope(kid,observed=False,kind='conflict');r=f.sources[f.keys[kid]['label_scope_id']][2]['rows'][0];self.assertEqual(r['status'],'HELD_CONFLICT');f.replace_label(kid,forced=('LABEL_CONFLICT','CONFLICT'));f.seal_label(refresh=True);self.vec(f.call(),(1,1,1,0,0,0,1));f.replace_label(kid,forced=('LABEL_OTHER_HELD','OTHER_CONTROLLED'));f.seal_label(refresh=True);self.vec(f.call(),(1,1,1,0,0,0,1));f.replace_label(kid,forced=('LABEL_WRONG_IDENTITY_OR_STATISTIC','IDENTITY_STATISTIC'));f.seal_label(refresh=True);self.vec(f.call(),(1,1,0,0,0,0,1))


if __name__ == "__main__":
    unittest.main()
