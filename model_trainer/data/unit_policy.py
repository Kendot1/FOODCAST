"""Strict explicit row unit identity: no inter-row unit inference."""
UNIT_POLICY_ID = "explicit-row-unit-v1"
UNIT_AUDIT_ATTR = "unit_eligibility"
SOURCE_FINGERPRINT_PREFIX = "price-source-v4-explicit-unit-origin-grid:"

# Exactly the explicit unit spellings/canonical values of the prior normalizer.
# Product/variant annotations may reject a contradiction, never supply a unit.
_UNIT_ALIASES = {
    'per kg': 'kg', 'kilogram': 'kg', 'pc': 'piece', 'per piece': 'piece',
    'l': 'liter', '1 liter': 'liter', '1l': 'liter', '350 ml': '350ml',
    'milliliter': 'ml', 'btl': 'bottle',
}
CANONICAL_UNITS = frozenset(_UNIT_ALIASES.values())
HOLD_REASONS = frozenset({
    "missing_unit", "unsupported_unit", "invalid_unit_type",
    "explicit_variant_unit_conflict", "ambiguous_same_day_observed_sibling",
})


def normalize_unit_token(value):
    token = value.strip().lower()
    return _UNIT_ALIASES.get(token, token)


def classify_explicit_unit(raw_unit, category, product, variant):
    """Return canonical explicit unit and None, or (None, reason)."""
    if raw_unit is None:
        return None, "missing_unit"
    if not isinstance(raw_unit, str):
        return None, "invalid_unit_type"
    token = normalize_unit_token(raw_unit)
    if token in {"", "unknown", "null", "none"}:
        return None, "missing_unit"
    if token not in CANONICAL_UNITS:
        return None, "unsupported_unit"
    expected = None
    if category == "Oils":
        expected = {"1l": "liter", "350ml": "350ml"}.get(variant.lower())
    if product == "Chicken Egg":
        if expected is not None and expected != "piece":
            return None, "explicit_variant_unit_conflict"
        expected = "piece"
    if expected is not None and token != expected:
        return None, "explicit_variant_unit_conflict"
    return token, None


def is_current_source_fingerprint(value):
    if not isinstance(value, str) or not value.startswith(SOURCE_FINGERPRINT_PREFIX):
        return False
    digest = value[len(SOURCE_FINGERPRINT_PREFIX):]
    return len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)


def require_unit_audit(audit):
    """Validate aggregate accounting; this does not authenticate a source."""
    if not isinstance(audit, dict) or audit.get("policy_id") != UNIT_POLICY_ID:
        raise ValueError("Missing or incompatible explicit-row unit coverage")
    counts = (
        "raw_rows", "structurally_invalid_rows", "structurally_valid_rows",
        "structurally_valid_observed_rows", "structurally_valid_nonobserved_rows",
        "unit_held_rows", "unit_held_observed_rows", "unit_held_nonobserved_rows",
        "eligible_raw_rows", "eligible_observed_raw_rows", "eligible_nonobserved_raw_rows",
        "canonical_observed_rows", "identical_observed_duplicates_collapsed",
        "daily_panel_rows", "nonobserved_input_price_rows",
    )
    if any(type(audit.get(k)) is not int or audit[k] < 0 for k in counts):
        raise ValueError("Invalid explicit-row unit coverage counts")
    reasons = audit.get("unit_held_reasons")
    if (not isinstance(reasons, dict) or set(reasons) - HOLD_REASONS
            or any(type(n) is not int or n <= 0 for n in reasons.values())):
        raise ValueError("Invalid explicit-row unit hold reasons")
    if not (
        audit["raw_rows"] == audit["structurally_invalid_rows"] + audit["structurally_valid_rows"]
        and audit["structurally_valid_rows"] ==
            audit["structurally_valid_observed_rows"] + audit["structurally_valid_nonobserved_rows"]
        and audit["structurally_valid_rows"] == audit["unit_held_rows"] + audit["eligible_raw_rows"]
        and audit["unit_held_rows"] == sum(reasons.values()) ==
            audit["unit_held_observed_rows"] + audit["unit_held_nonobserved_rows"]
        and audit["eligible_raw_rows"] ==
            audit["eligible_observed_raw_rows"] + audit["eligible_nonobserved_raw_rows"]
        and audit["structurally_valid_observed_rows"] ==
            audit["eligible_observed_raw_rows"] + audit["unit_held_observed_rows"]
        and audit["structurally_valid_nonobserved_rows"] ==
            audit["eligible_nonobserved_raw_rows"] + audit["unit_held_nonobserved_rows"]
        and audit["eligible_observed_raw_rows"] ==
            audit["canonical_observed_rows"] + audit["identical_observed_duplicates_collapsed"]
        and audit["canonical_observed_rows"] + audit["nonobserved_input_price_rows"] <= audit["daily_panel_rows"]
        and (audit["eligible_raw_rows"] > 0 or audit["daily_panel_rows"] == 0)
    ):
        raise ValueError("Explicit-row unit coverage does not reconcile")
    return {"policy_id": UNIT_POLICY_ID, **{k: audit[k] for k in counts},
            "unit_held_reasons": dict(sorted(reasons.items()))}


class UnitEligibilityHold(ValueError):
    def __init__(self, audit):
        self.unit_audit = require_unit_audit(audit)
        super().__init__(
            "No explicitly eligible unit rows: "
            f"raw={audit['raw_rows']}, structurally_valid={audit['structurally_valid_rows']}, "
            f"unit_held={audit['unit_held_rows']}, eligible=0")


def has_current_unit_bundle(metadata):
    if not isinstance(metadata, dict) or not is_current_source_fingerprint(metadata.get("data_fingerprint")):
        return False
    try:
        source = metadata["metrics"]["source_data"]
        audit = require_unit_audit(source["unit_eligibility"])
    except (TypeError, KeyError, ValueError):
        return False
    return (source.get("origin_calendar_policy") == "eligible-prefix-serving-grid-v1"
            and audit["eligible_raw_rows"] > 0 and audit["daily_panel_rows"] > 0
            and audit["canonical_observed_rows"] > 0)


def require_current_unit_bundle(metadata):
    if not has_current_unit_bundle(metadata):
        raise ValueError("Incompatible or missing explicit-row unit policy; legacy bundle is held")


def require_complete_unit_coverage(audit):
    audit = require_unit_audit(audit)
    if audit["unit_held_rows"]:
        raise ValueError(
            f"Unit-held coverage is not complete: {audit['unit_held_rows']} held of "
            f"{audit['structurally_valid_rows']} structurally valid raw rows")
