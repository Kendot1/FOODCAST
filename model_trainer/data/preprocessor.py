"""Causal daily panel construction. Imputed inputs are never scored as truth."""
import re
from datetime import datetime
import numpy as np
import pandas as pd
from config.settings import get_settings
from data.unit_policy import (
    CANONICAL_UNITS, UNIT_AUDIT_ATTR, UNIT_POLICY_ID, UnitEligibilityHold,
    classify_explicit_unit, normalize_unit_token, require_unit_audit,
)

SERIES_KEY = ['product_category', 'product_name', 'product_variant', 'origin', 'unit']


def normalize_unit(value):
    value = str(value) if pd.notna(value) else 'unknown'
    return normalize_unit_token(value)


def source_date(source):
    match = re.search(r'([A-Za-z]+)-(\d{1,2})-(\d{4})', str(source))
    try:
        return pd.Timestamp(datetime.strptime(' '.join(match.groups()), '%B %d %Y')) if match else pd.NaT
    except ValueError:
        return pd.NaT


class DataPreprocessor:
    REQUIRED_COLUMNS = SERIES_KEY + ['report_date', 'price_index']

    @staticmethod
    def source_target_availability(clean, available_through):
        """Apply the report-date availability assumption to observed labels."""
        try:
            cutoff = pd.Timestamp(available_through)
        except (TypeError, ValueError) as exc:
            raise ValueError("Availability cutoff must be an ISO timestamp") from exc
        if cutoff.tzinfo is None:
            raise ValueError("Availability cutoff must include a timezone")
        cutoff = cutoff.tz_convert("UTC")
        cutoff_date = cutoff.tz_convert("Asia/Manila").date()

        observed = clean.get("is_observed", pd.Series(False, index=clean.index))
        observed = observed.fillna(False).astype(bool)
        total_observed = int(observed.sum())
        dates = pd.to_datetime(clean.get(
            "report_date", pd.Series(pd.NaT, index=clean.index)), errors="coerce")
        in_date_scope = dates.dt.date <= cutoff_date
        eligible = observed & in_date_scope
        mask = eligible.rename("report_date_label_available")
        audit = {
            "status": "report_date_based",
            "availability_assumption": "available_by_end_of_report_date_in_Asia/Manila",
            "fit_availability_cutoff_utc": cutoff.isoformat(timespec="microseconds"),
            "fit_report_date_cutoff_manila": cutoff_date.isoformat(),
            "observed_training_labels": total_observed,
            "labels_with_report_date": int((observed & dates.notna()).sum()),
            "labels_available_by_fit_cutoff": int(eligible.sum()),
            "labels_without_report_date": int((observed & dates.isna()).sum()),
            "labels_after_fit_cutoff": int((observed & dates.notna() & ~in_date_scope).sum()),
            "coverage": float(eligible.sum() / total_observed) if total_observed else None,
        }
        return mask, audit

    @staticmethod
    def origin_calendar_view(clean, cutoff_date, max_fill_days):
        """Serving-grid inputs from the prefix only; no labels are invented.

        Each eligible series starts at its earliest eligible row, not a future
        endpoint. Extend to the cutoff using the existing bounded causal fill.
        """
        required = set(SERIES_KEY + ["report_date", "is_observed", "observed_price"])
        if not required.issubset(clean.columns):
            raise ValueError("Origin calendar requires validated price inputs")
        cutoff = pd.Timestamp(cutoff_date)
        if pd.isna(cutoff) or cutoff.tzinfo is not None or cutoff != cutoff.normalize():
            raise ValueError("Origin calendar requires a normalized, timezone-free report date")
        dates = pd.to_datetime(clean.report_date, errors="coerce")
        if dates.isna().any() or not clean.unit.isin(CANONICAL_UNITS).all():
            raise ValueError("Origin calendar requires known units and valid dates")
        prefix = clean.loc[dates <= cutoff].copy()
        prefix["report_date"] = dates.loc[dates <= cutoff].to_numpy()
        # Never copy the snapshot-wide unit audit to an origin-specific view.
        prefix.attrs.pop(UNIT_AUDIT_ATTR, None)
        if prefix.duplicated(SERIES_KEY + ["report_date"]).any():
            raise ValueError("Duplicate validated series/date")
        groups = []
        for key, history in prefix.groupby(SERIES_KEY, sort=True):
            history = history.set_index("report_date").sort_index()
            history = history.reindex(pd.date_range(history.index.min(), cutoff, freq="D"))
            for column, value in zip(SERIES_KEY, key):
                history[column] = value
            history["is_observed"] = history.is_observed.fillna(False).astype(bool)
            history["observed_price"] = history.observed_price.where(history.is_observed)
            history["price_index"] = history.observed_price.ffill(limit=max_fill_days)
            history.index.name = "report_date"
            groups.append(history.reset_index())
        view = (pd.concat(groups, ignore_index=True).sort_values(
            SERIES_KEY + ["report_date"]).reset_index(drop=True)
            if groups else prefix)
        observed = view.is_observed.fillna(False).astype(bool)
        origin_rows = view.loc[view.report_date == cutoff]
        finite_origin = int(np.isfinite(origin_rows.price_index).sum())
        audit = {
            "origin_calendar_policy": "eligible-prefix-serving-grid-v1",
            "origin_report_date": cutoff.date().isoformat(),
            "origin_calendar_rows": int(len(view)),
            "origin_calendar_series": int(len(origin_rows)),
            "origin_available_series": finite_origin,
            "origin_unavailable_series": int(len(origin_rows) - finite_origin),
            "observed_rows": int(observed.sum()),
            "observations_available_by_cutoff": int((observed & view.observed_price.notna()).sum()),
            "observed_rows_excluded": int((observed & view.observed_price.isna()).sum()),
            "input_price_rows_after_causal_fill": int(view.price_index.notna().sum()),
            "nonobserved_input_price_rows": int((~observed & view.price_index.notna()).sum()),
        }
        return view, audit

    @staticmethod
    def source_input_view(clean, available_through):
        """Rebuild causal inputs using report dates through the origin-day cutoff.

        The returned frame keeps ``observed_price`` and ``is_observed`` as truth
        labels. Only ``price_index`` is masked and forward-filled for features.
        Prices are assumed to be available by the end of their report date.
        """
        required = {"report_date", "is_observed", "observed_price"}
        if not required.issubset(clean.columns):
            raise ValueError("As-of price inputs require report dates and observed labels")
        try:
            cutoff = pd.Timestamp(available_through)
        except (TypeError, ValueError) as exc:
            raise ValueError("Availability cutoff must be an ISO timestamp") from exc
        if cutoff.tzinfo is None:
            raise ValueError("Availability cutoff must include a timezone")
        cutoff = cutoff.tz_convert("UTC")

        cutoff_date = cutoff.tz_convert("Asia/Manila").date()
        view, audit = DataPreprocessor.origin_calendar_view(
            clean, cutoff_date, get_settings().max_fill_days)
        audit.update({
            "report_date_as_of_utc": cutoff.isoformat(timespec="microseconds"),
            "report_date_cutoff_manila": cutoff_date.isoformat(),
            "rows_after_report_date_cutoff": int(
                (pd.to_datetime(clean.report_date).dt.date > cutoff_date).sum()),
        })
        return view, audit

    def validate(self, df):
        missing = set(self.REQUIRED_COLUMNS) - set(df.columns)
        if missing:
            raise ValueError(f'Missing required columns: {sorted(missing)}')
        raw_rows = len(df)
        df = df.copy().reset_index(drop=True)
        df['report_date'] = pd.to_datetime(df.report_date, errors='coerce').dt.normalize()
        df['price_index'] = pd.to_numeric(df.price_index, errors='coerce')
        for col in SERIES_KEY[:-1]:
            df[col] = df[col].fillna('Unknown').astype(str).str.strip()
        df['product_variant'] = df.product_variant.replace({'': 'Standard', 'Unknown': 'Standard', 'null': 'Standard'})
        df = df[df.report_date.notna() & np.isfinite(df.price_index) & (df.price_index > 0)].copy()
        df = df[~df.product_name.isin(['', 'Unknown']) & ~df.product_category.isin(['', 'Unknown'])].copy()
        if df.empty:
            raise ValueError('No valid price rows')
        if 'is_observed' in df:
            if not df.is_observed.dropna().isin([True, False]).all():
                raise ValueError('is_observed must be boolean')
            df['is_observed'] = df.is_observed.fillna(False).astype(bool)
        elif 'source_pdf' in df:
            dates = df.source_pdf.map(source_date)
            df['is_observed'] = dates.eq(df.report_date)
        else:
            raise ValueError('Provide is_observed provenance or dated source_pdf URLs')
        # Eligibility is row-local. Nothing in another date or copied row can
        # supply a missing unit. Retain aggregate held evidence before filtering.
        def unit_value(value):
            if value is None or value is pd.NA or value is pd.NaT:
                return None
            if isinstance(value, (float, np.floating)) and np.isnan(value):
                return None
            return value
        classified = [
            classify_explicit_unit(unit_value(unit), category, product, variant)
            for unit, category, product, variant in df[
                ['unit', 'product_category', 'product_name', 'product_variant']
            ].itertuples(index=False, name=None)
        ]
        df['unit'] = [unit for unit, _ in classified]
        df['_unit_hold'] = [reason for _, reason in classified]
        # A same-day rejected *observed* sibling cannot be resolved against a
        # known unit. Hold that partial identity/day rather than hide ambiguity.
        day_key = SERIES_KEY[:-1] + ['report_date']
        rejected_observed = df['_unit_hold'].notna() & df.is_observed
        ambiguous = set(df.loc[rejected_observed, day_key].itertuples(index=False, name=None))
        if ambiguous:
            matches = pd.MultiIndex.from_frame(df[day_key]).isin(ambiguous)
            df.loc[df['_unit_hold'].isna() & matches, '_unit_hold'] = (
                'ambiguous_same_day_observed_sibling')
        held = df['_unit_hold'].notna()
        observed = df.is_observed
        audit = {
            'policy_id': UNIT_POLICY_ID,
            'raw_rows': raw_rows,
            'structurally_invalid_rows': raw_rows - len(df),
            'structurally_valid_rows': len(df),
            'structurally_valid_observed_rows': int(observed.sum()),
            'structurally_valid_nonobserved_rows': int((~observed).sum()),
            'unit_held_rows': int(held.sum()),
            'unit_held_observed_rows': int((held & observed).sum()),
            'unit_held_nonobserved_rows': int((held & ~observed).sum()),
            'eligible_raw_rows': int((~held).sum()),
            'eligible_observed_raw_rows': int((~held & observed).sum()),
            'eligible_nonobserved_raw_rows': int((~held & ~observed).sum()),
            'unit_held_reasons': {k: int(v) for k, v in
                                  df.loc[held, '_unit_hold'].value_counts().items()},
            'canonical_observed_rows': 0,
            'identical_observed_duplicates_collapsed': 0,
            'daily_panel_rows': 0,
            'nonobserved_input_price_rows': 0,
        }
        df = df.loc[~held].drop(columns=['_unit_hold']).copy()
        if df.empty:
            raise UnitEligibilityHold(audit)
        # Copied/unknown rows are not new observations. Reconstruct filling causally.
        df['price_index'] = df.price_index.where(df.is_observed)
        duplicates = df.duplicated(SERIES_KEY + ['report_date'], keep=False)
        if duplicates.any():
            conflicting = df.loc[duplicates].groupby(SERIES_KEY + ['report_date']).price_index.nunique()
            if (conflicting > 1).any():
                raise ValueError('Conflicting observed prices for the same series/date')
        df = df.sort_values('is_observed', ascending=False).drop_duplicates(SERIES_KEY + ['report_date'])
        groups = []
        for key, group in df.groupby(SERIES_KEY, sort=True):
            group = group.set_index('report_date').sort_index()
            group = group.reindex(pd.date_range(group.index.min(), group.index.max(), freq='D'))
            for col, value in zip(SERIES_KEY, key):
                group[col] = value
            group['is_observed'] = group.is_observed.fillna(False).astype(bool)
            group['observed_price'] = group.price_index.where(group.is_observed)
            group['price_index'] = group.observed_price.ffill(limit=get_settings().max_fill_days)
            group.index.name = 'report_date'
            groups.append(group.reset_index())
        panel = pd.concat(groups, ignore_index=True).sort_values(SERIES_KEY + ['report_date']).reset_index(drop=True)
        audit['canonical_observed_rows'] = int(panel.is_observed.sum())
        audit['identical_observed_duplicates_collapsed'] = (
            audit['eligible_observed_raw_rows'] - audit['canonical_observed_rows'])
        audit['daily_panel_rows'] = len(panel)
        audit['nonobserved_input_price_rows'] = int((~panel.is_observed & panel.price_index.notna()).sum())
        panel.attrs[UNIT_AUDIT_ATTR] = require_unit_audit(audit)
        return panel

    @staticmethod
    def unit_eligibility(clean):
        audit = require_unit_audit(clean.attrs.get(UNIT_AUDIT_ATTR))
        if (not clean.unit.isin(CANONICAL_UNITS).all()
                or audit['daily_panel_rows'] != len(clean)
                or audit['canonical_observed_rows'] != int(clean.is_observed.sum())
                or audit['nonobserved_input_price_rows'] != int(
                    (~clean.is_observed & clean.price_index.notna()).sum())):
            raise ValueError('Invalid unit eligibility panel')
        return audit

    @staticmethod
    def time_split(df, test_size=0.15):
        dates = np.sort(df.report_date.unique())
        if not 0 < test_size < 1 or len(dates) < 2:
            raise ValueError('Need at least two dates and a split fraction between zero and one')
        cutoff = dates[max(1, min(len(dates)-1, int(len(dates)*(1-test_size))))]
        return df[df.report_date < cutoff].copy(), df[df.report_date >= cutoff].copy()

    @staticmethod
    def split_three(df, validation_size=0.15, test_size=0.15):
        if min(validation_size, test_size) <= 0 or validation_size + test_size >= 1:
            raise ValueError('Invalid chronological split fractions')
        dates = np.sort(df.report_date.unique())
        a, b = int(len(dates)*(1-validation_size-test_size)), int(len(dates)*(1-test_size))
        if not 0 < a < b < len(dates):
            raise ValueError('Not enough distinct dates for three partitions')
        return (df[df.report_date < dates[a]].copy(),
                df[(df.report_date >= dates[a]) & (df.report_date < dates[b])].copy(),
                df[df.report_date >= dates[b]].copy())
