"""Versioned identity of raw and effective validated price-only model inputs.

This content identity supports matched diagnostic populations only. It does
not establish source eligibility, publication time, or point-in-time truth.
"""
from datetime import date, datetime
from decimal import Decimal
import hashlib
import json
import math

import numpy as np
import pandas as pd

from data.unit_policy import (
    SOURCE_FINGERPRINT_PREFIX, UNIT_AUDIT_ATTR, UNIT_POLICY_ID,
    is_current_source_fingerprint, require_unit_audit,
)


def _typed_scalar(value):
    # DataFrame scalar types can change validator behavior even when their
    # display strings agree (None/"None", True/"True", numeric/text dates).
    if value is None or value is pd.NA or value is pd.NaT:
        return ["null"]
    if isinstance(value, str):
        return ["text", value]
    if isinstance(value, (bool, np.bool_)):
        return ["bool", bool(value)]
    if isinstance(value, (int, np.integer)):
        return ["integer", str(int(value))]
    if isinstance(value, (float, np.floating)):
        if isinstance(value, np.floating) and value.dtype.itemsize > 8:
            raise ValueError("Unsupported extended-precision source fingerprint scalar")
        number = float(value)
        return ["null"] if math.isnan(number) else ["float", number.hex()]
    if isinstance(value, pd.Timestamp):
        return ["timestamp", value.isoformat()]
    if isinstance(value, np.datetime64):
        return ["null"] if np.isnat(value) else ["datetime64", str(value.dtype), str(value)]
    if isinstance(value, datetime):
        return ["datetime", value.isoformat(), value.fold]
    if isinstance(value, date):
        return ["date", value.isoformat()]
    if isinstance(value, Decimal):
        return ["decimal", str(value)]
    # Never identify unfamiliar objects using their potentially colliding str().
    raise ValueError("Unsupported source fingerprint scalar type")


def _json_line(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"


def _update_frame(digest, label, frame, columns, *, normalize_observed=False):
    if not frame.columns.is_unique or not set(columns).issubset(frame.columns):
        raise ValueError("Invalid source fingerprint columns")
    stable = frame[columns].copy()
    if normalize_observed and "is_observed" in columns:
        observed = stable["is_observed"]
        # Match the validator's accepted booleans/null interpretation.
        # Invalid explicit flags in raw input are held conservatively even
        # if validation would discard the row for another reason.
        if not observed.dropna().isin([True, False]).all():
            raise ValueError("is_observed must be boolean")
        stable["is_observed"] = observed.fillna(False).astype(bool)
    # Type-tagged JSON, schema, count, sorted rows (including duplicates).
    # The additional validated frame below binds any order-dependent parsing.
    digest.update(_json_line(["frame", label, columns, len(stable)]))
    for line in sorted(_json_line([_typed_scalar(v) for v in row])
                       for row in stable.itertuples(index=False, name=None)):
        digest.update(line)


def source_fingerprint(raw, series_key, validated):
    """Hash typed raw inputs and the exact validated effective daily panel.

    The caller passes the panel produced from raw by DataPreprocessor.validate,
    not a separately sourced population. This captures validation's effective
    series/date/price/observed labels and imputed inputs without changing its
    eligibility, normalization, or chronology rules.
    """
    if not raw.columns.is_unique:
        raise ValueError("Invalid source fingerprint columns")
    raw_columns = [c for c in list(series_key) + [
        "report_date", "price_index", "source_pdf", "is_observed"
    ] if c in raw.columns]
    validated_columns = list(series_key) + [
        "report_date", "price_index", "observed_price", "is_observed"
    ]
    digest = hashlib.sha256()
    digest.update(SOURCE_FINGERPRINT_PREFIX.encode("ascii") + b"\0")
    audit = require_unit_audit(validated.attrs.get(UNIT_AUDIT_ATTR))
    digest.update(_json_line(["unit_policy", UNIT_POLICY_ID, audit]))
    _update_frame(digest, "raw", raw, raw_columns, normalize_observed=True)
    _update_frame(digest, "validated", validated, validated_columns)
    return SOURCE_FINGERPRINT_PREFIX + digest.hexdigest()


def same_source_fingerprint(left, right):
    """Old unversioned/v2 or malformed digests cannot prove matched source rows."""
    if not isinstance(left, str) or not isinstance(right, str) or left != right:
        return False
    return is_current_source_fingerprint(left)
