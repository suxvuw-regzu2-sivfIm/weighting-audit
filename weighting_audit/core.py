"""Paired evaluation of history versus no-history estimates.

No fitting, temporal validation, sampling mechanism inference or causality claims
are performed by this package. All outputs pertain to the supplied predictions.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np
import pandas as pd

_UNIT_FACTORS = {"Ah": 1000.0, "mAh": 1.0, "uAh": 0.001}


@dataclass
class AuditResult:
    summary: dict
    per_cell: pd.DataFrame
    valid_records: pd.DataFrame
    dropped_records: int


def _unit_factor(name: str) -> float:
    if name not in _UNIT_FACTORS:
        raise ValueError(f"Unsupported capacity unit {name!r}. Allowed: Ah, mAh, uAh; do not mix capacity with SOH fractions.")
    return _UNIT_FACTORS[name]


def audit(
    frame: pd.DataFrame,
    *,
    cell_col: str = "cell",
    true_col: str = "q_Ah",
    baseline_col: str = "baseline_Ah",
    history_col: str = "history_Ah",
    record_col: str | None = "record_key",
    true_unit: str = "Ah",
    baseline_unit: str = "Ah",
    history_unit: str = "Ah",
    missing: str = "error",
    reversal_tolerance_mAh: float = 1e-10,
) -> AuditResult:
    """Compute paired record- and cell-weighted MAE differences.

    Positive increments = history raises MAE. A sign reversal is reported only
    when record and cell increments have strictly opposite signs. Missing values
    default to a hard error; `missing='drop'` deletes the same rows for BOTH
    estimators, avoiding unequal evaluation populations. All errors are in mAh.

    Source data must already be out-of-fold or otherwise held-out predictions.
    """
    if missing not in ("error", "drop"):
        raise ValueError("missing must be 'error' or 'drop'")
    if not math.isfinite(reversal_tolerance_mAh) or reversal_tolerance_mAh < 0:
        raise ValueError('reversal_tolerance_mAh must be finite and nonnegative')
    if record_col is not None and record_col == cell_col:
        raise ValueError("record_col must differ from cell_col")
    required = [cell_col, true_col, baseline_col, history_col]
    if record_col is not None: required.append(record_col)
    if len(required) != len(set(required)):
        raise ValueError("column names for cell, truth, baseline, history and record must be distinct")
    absent = [c for c in required if c not in frame.columns]
    if absent:
        raise ValueError(f"Missing required columns: {absent}")
    if frame.empty:
        raise ValueError("No prediction records")
    d = frame[required].copy(deep=True)
    for c in [true_col, baseline_col, history_col]:
        # Do not silently treat nonnumeric text as zero or null.
        try:
            d[c] = pd.to_numeric(d[c], errors="raise")
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Column {c!r} must contain numeric capacity values") from exc
        d[c] = d[c].astype(float)
    invalid = (d[required].isna().any(axis=1) |
               ~np.isfinite(d[[true_col, baseline_col, history_col]]).all(axis=1))
    dropped = int(invalid.sum())
    if dropped and missing == 'error':
        raise ValueError(f"{dropped} incomplete/nonfinite rows; pass missing='drop' only if defensible")
    if dropped:
        d = d.loc[~invalid].copy()
    if d.empty:
        raise ValueError("No complete paired records remain")
    if record_col is not None and d[record_col].duplicated().any():
        n_dup = int(d[record_col].duplicated().sum())
        raise ValueError(f"Duplicate record identifiers ({n_dup} extra rows). Deduplicate using source provenance before auditing.")
    for c,unit in [(true_col,true_unit),(baseline_col,baseline_unit),(history_col,history_unit)]:
        d[c+"__mAh"] = d[c] * _unit_factor(unit)
        if (d[c+"__mAh"] < 0).any():
            raise ValueError(f"Negative absolute capacity values in {c}. This tool expects capacities, not signed residuals.")
    if not np.isfinite(d[[c+"__mAh" for c in [true_col, baseline_col, history_col]]].to_numpy()).all():
        raise ValueError("Unit conversion overflowed to nonfinite capacity; verify declared units")
    y = d[true_col+"__mAh"].to_numpy()
    d['error_baseline_mAh'] = np.abs(d[baseline_col+"__mAh"].to_numpy()-y)
    d['error_history_mAh'] = np.abs(d[history_col+"__mAh"].to_numpy()-y)
    d['delta_mAh'] = d.error_history_mAh-d.error_baseline_mAh
    if not np.isfinite(d[['error_baseline_mAh','error_history_mAh','delta_mAh']].to_numpy()).all():
        raise ValueError('Computed errors are nonfinite; inspect capacity magnitude and units')
    g = d.groupby(cell_col,sort=True,observed=True)
    pc = g.agg(n_records=('delta_mAh','size'),
               baseline_MAE_mAh=('error_baseline_mAh','mean'),
               history_MAE_mAh=('error_history_mAh','mean'),
               delta_mAh=('delta_mAh','mean')).reset_index()
    rb = float(d.error_baseline_mAh.mean())
    rh = float(d.error_history_mAh.mean())
    cb = float(pc.baseline_MAE_mAh.mean())
    ch = float(pc.history_MAE_mAh.mean())
    dr = rh-rb;dc=ch-cb
    n = pc.n_records.to_numpy(float);dd = pc.delta_mAh.to_numpy(float)
    covariance = float(np.mean((n-n.mean())*(dd-dd.mean())))
    identity = covariance/float(n.mean())
    if not np.isclose(dr-dc,identity,rtol=1e-10,atol=1e-8):
        raise AssertionError("Record–cell weighting identity failed; inspect precision and input keys")
    sign = lambda v: int(v>reversal_tolerance_mAh)-int(v< -reversal_tolerance_mAh)
    n_better = int((pc.delta_mAh < -reversal_tolerance_mAh).sum())
    summary = {
        'n_records': int(len(d)), 'n_cells': int(len(pc)), 'dropped_records': dropped,
        'record_MAE_baseline_mAh': rb,'record_MAE_history_mAh': rh,'record_delta_mAh': dr,
        'cell_MAE_baseline_mAh':cb,'cell_MAE_history_mAh':ch,'cell_delta_mAh':dc,
        'sign_reversal': bool(sign(dr)*sign(dc)<0),
        'record_increment_sign':sign(dr), 'cell_increment_sign':sign(dc),
        'n_cells_better_with_history':n_better,
        'n_cells_worse_with_history':int((pc.delta_mAh>reversal_tolerance_mAh).sum()),
        'median_cell_delta_mAh':float(pc.delta_mAh.median()),
        'covariance_count_delta_mAh':covariance,
        'weighting_identity_gap_mAh':float(dr-dc),
        'weighting_identity_covariance_over_mean_n_mAh':identity,
        'record_count_min':int(pc.n_records.min()),
        'record_count_median':float(pc.n_records.median()),
        'record_count_max':int(pc.n_records.max()),
        'estimator_note':"Positive increment = increased error. Both estimands are valid for different target populations.",
        'limitation':"Post-hoc audit of supplied predictions only: no model-training, leakage, selection-bias or causal validation."
    }
    return AuditResult(summary,pc,d,dropped)


def audit_associations(
    per_cell: pd.DataFrame,
    *,
    interval_col: str | None = None,
) -> dict:
    """Descriptive Spearman rho across cells (p-values are NOT cluster-aware).

    For inferential intervals use cluster-level re-sampling and clearly specify
    the dependence hierarchy. n_records often reflects the observation process.
    """
    from scipy.stats import spearmanr
    out={}
    for name in ['n_records']+([interval_col] if interval_col else []):
        if name not in per_cell:
            raise ValueError(f'Unavailable per-cell descriptor: {name}')
        t=per_cell[[name,'delta_mAh']].replace([np.inf,-np.inf],np.nan).dropna()
        if len(t)<3 or t[name].nunique()<2 or t.delta_mAh.nunique()<2:
            out[name]={'n_cells':int(len(t)),'rho':None,'p_naive':None};continue
        rr=spearmanr(t[name],t.delta_mAh)
        out[name]={'n_cells':int(len(t)),'rho':float(rr.statistic),'p_naive':float(rr.pvalue)}
    out['interpretation']='Descriptive correlation; unclustered p-values are not independent-cell causal evidence.'
    return out
