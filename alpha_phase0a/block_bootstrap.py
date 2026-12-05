"""Project Alpha Phase 3 WP15 #9: correlation-aware uncertainty via a
block (day-cluster) bootstrap, never a naive i.i.d. standard error on raw
trade counts, and never a bare claim of "statistical equivalence" from
similar point estimates alone (Phase 2's own benchmark report did
exactly that -- flagged and corrected here).
"""
from __future__ import annotations

import random
import statistics
from collections import defaultdict


def cluster_by_day(rows: list[dict], time_field: str = "bar_close_utc") -> dict[str, list[dict]]:
    clusters = defaultdict(list)
    for r in rows:
        clusters[r[time_field][:10]].append(r)
    return clusters


def block_bootstrap_mean_ci(rows: list[dict], value_field: str, n_resamples: int = 2000,
                            seed: int = 20261205) -> dict:
    """Resamples whole DAY-CLUSTERS with replacement (not individual
    trades) -- the correct unit given concurrent, correlated signals
    across pairs on the same day. Returns the point estimate, a 95% CI,
    the effective sample size (number of clusters, not trades), and
    whether the comparison value (if given) is covered."""
    clusters = cluster_by_day(rows)
    cluster_list = list(clusters.values())
    n_clusters = len(cluster_list)
    point_values = [float(r[value_field]) for r in rows if r.get(value_field) not in (None, "")]
    point_estimate = statistics.fmean(point_values) if point_values else None

    rng = random.Random(seed)
    means = []
    for _ in range(n_resamples):
        sample_clusters = [cluster_list[rng.randrange(n_clusters)] for _ in range(n_clusters)]
        pooled = [float(r[value_field]) for c in sample_clusters for r in c if r.get(value_field) not in (None, "")]
        if pooled:
            means.append(statistics.fmean(pooled))
    means.sort()
    lo = means[int(0.025 * len(means))] if means else None
    hi = means[int(0.975 * len(means)) - 1] if means else None
    return {"point_estimate": point_estimate, "ci_low": lo, "ci_high": hi,
            "n_trades": len(point_values), "n_day_clusters": n_clusters, "n_resamples": n_resamples}


def cis_overlap(ci_a: dict, ci_b: dict) -> bool:
    """The correct test for "statistically indistinguishable" under this
    methodology: do the two bootstrap CIs overlap. A similar point
    estimate alone is NOT sufficient -- this is what Phase 2's benchmark
    report claimed without checking."""
    if ci_a["ci_low"] is None or ci_b["ci_low"] is None:
        return False
    return ci_a["ci_low"] <= ci_b["ci_high"] and ci_b["ci_low"] <= ci_a["ci_high"]


# ---------------------------------------------------------------------------
# Phase 3 Gate D: serial-dependence-aware inference (moving-block bootstrap
# over CALENDAR DAYS, empty days included) and an estimated effective sample
# size. `cluster_by_day()` / `block_bootstrap_mean_ci()` above treat each
# non-empty day as independent; they cannot see dependence BETWEEN adjacent
# days or the overlap of 30-hour trade windows (a window routinely spans
# three calendar days). The functions below can.
# ---------------------------------------------------------------------------
import numpy as np  # noqa: E402
from datetime import datetime as _dt  # noqa: E402

PRIMARY_BLOCK_DAYS = 5          # frozen primary: one trading week; sensitivity reported at 1,2,3,5,10,20
SENSITIVITY_BLOCK_DAYS = (1, 2, 3, 5, 10, 20)
DEFAULT_RESAMPLES = 10000
DEFAULT_SEED = 20261205


def daily_arrays(rows: list[dict], value_field: str, time_field: str = "bar_close_utc"):
    """Per-calendar-day (sum, count) arrays spanning first..last day, empty days kept as zeros."""
    pts = [(_dt.fromisoformat(r[time_field]).date(), float(r[value_field])) for r in rows
           if r.get(value_field) not in (None, "")]
    if not pts:
        return np.zeros(0), np.zeros(0), np.array([])
    d0 = min(p[0] for p in pts)
    n_days = (max(p[0] for p in pts) - d0).days + 1
    sums, counts = np.zeros(n_days), np.zeros(n_days)
    for d, v in pts:
        i = (d - d0).days
        sums[i] += v
        counts[i] += 1
    return sums, counts, np.array([v for _, v in pts])


def moving_block_means(sums: np.ndarray, counts: np.ndarray, block_days: int, n_resamples: int, seed: int,
                       circular: bool = True) -> np.ndarray:
    """Bootstrap distribution of the pooled mean (ratio of resampled sums to resampled counts) under a
    moving-block resampling of consecutive calendar days of length `block_days`."""
    D = len(sums)
    rng = np.random.default_rng(seed)
    L = max(1, min(block_days, D))
    m = int(np.ceil(D / L))
    hi = D if circular else D - L + 1
    starts = rng.integers(0, hi, size=(n_resamples, m))
    idx = (starts[:, :, None] + np.arange(L)[None, None, :]).reshape(n_resamples, m * L)[:, :D]
    if circular:
        idx = idx % D
    s, c = sums[idx].sum(axis=1), counts[idx].sum(axis=1)
    ok = c > 0
    return s[ok] / c[ok]


def mbb_mean_summary(rows: list[dict], value_field: str, block_days: int = PRIMARY_BLOCK_DAYS,
                     n_resamples: int = DEFAULT_RESAMPLES, seed: int = DEFAULT_SEED,
                     time_field: str = "bar_close_utc") -> dict:
    """Point estimate, 95% percentile CI, two-sided bootstrap p-value for mean=0, and an ESTIMATED effective
    sample size: ESS = s^2 / Var_boot(mean) -- the number of i.i.d. trades whose mean would be as precise as the
    observed (serially dependent, clustered) mean. This is a variance ratio, NOT the count of day clusters."""
    sums, counts, vals = daily_arrays(rows, value_field, time_field)
    if len(vals) < 2:
        return {"n_trades": int(len(vals)), "point_estimate": None}
    means = moving_block_means(sums, counts, block_days, n_resamples, seed)
    var_boot = float(np.var(means, ddof=1))
    s2 = float(np.var(vals, ddof=1))
    mean = float(vals.mean())
    p_le, p_ge = float((means <= 0).mean()), float((means >= 0).mean())
    return {"n_trades": int(len(vals)), "n_day_clusters_nonempty": int((counts > 0).sum()),
            "n_calendar_days": int(len(counts)), "block_days": block_days,
            "point_estimate": mean, "ci_low": float(np.percentile(means, 2.5)),
            "ci_high": float(np.percentile(means, 97.5)), "p_two_sided_vs_zero": min(1.0, 2 * min(p_le, p_ge)),
            "bootstrap_se": var_boot ** 0.5, "iid_se": (s2 / len(vals)) ** 0.5,
            "effective_sample_size": s2 / var_boot if var_boot > 0 else float("inf"),
            "design_effect": (len(vals) * var_boot / s2) if s2 > 0 else None}


def block_length_sensitivity(rows: list[dict], value_field: str, lengths=SENSITIVITY_BLOCK_DAYS,
                             n_resamples: int = DEFAULT_RESAMPLES, seed: int = DEFAULT_SEED) -> list[dict]:
    return [mbb_mean_summary(rows, value_field, L, n_resamples, seed) for L in lengths]


def daily_autocorrelation(rows: list[dict], value_field: str, max_lag: int = 10,
                          time_field: str = "bar_close_utc") -> list[float | None]:
    """Autocorrelation of the per-calendar-day MEAN value (days with no trades are skipped in the mean but
    kept as gaps: pairs are only formed from days that both have trades)."""
    sums, counts, _ = daily_arrays(rows, value_field, time_field)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean_by_day = np.where(counts > 0, sums / counts, np.nan)
    out = []
    mu = np.nanmean(mean_by_day)
    for lag in range(1, max_lag + 1):
        a, b = mean_by_day[:-lag] - mu, mean_by_day[lag:] - mu
        ok = ~(np.isnan(a) | np.isnan(b))
        denom = np.sqrt((a[ok] ** 2).sum() * (b[ok] ** 2).sum())
        out.append(float((a[ok] * b[ok]).sum() / denom) if ok.sum() > 2 and denom > 0 else None)
    return out


def paired_day_block_difference(rows_a: list[dict], rows_b: list[dict], value_field: str,
                                block_days: int = PRIMARY_BLOCK_DAYS, n_resamples: int = DEFAULT_RESAMPLES,
                                seed: int = DEFAULT_SEED, time_field: str = "bar_close_utc") -> dict:
    """Difference of two pooled means (a - b) using the SAME resampled calendar blocks for both samples,
    so shared market-wide day effects cancel the way they should."""
    ds = [_dt.fromisoformat(r[time_field]).date() for r in rows_a + rows_b if r.get(value_field) not in (None, "")]
    d0, d1 = min(ds), max(ds)
    n_days = (d1 - d0).days + 1

    def arr(rows):
        s, c = np.zeros(n_days), np.zeros(n_days)
        for r in rows:
            if r.get(value_field) in (None, ""):
                continue
            i = (_dt.fromisoformat(r[time_field]).date() - d0).days
            s[i] += float(r[value_field])
            c[i] += 1
        return s, c

    sa, ca = arr(rows_a)
    sb, cb = arr(rows_b)
    rng = np.random.default_rng(seed)
    L = max(1, min(block_days, n_days))
    m = int(np.ceil(n_days / L))
    starts = rng.integers(0, n_days, size=(n_resamples, m))
    idx = ((starts[:, :, None] + np.arange(L)[None, None, :]).reshape(n_resamples, m * L)[:, :n_days]) % n_days
    with np.errstate(invalid="ignore", divide="ignore"):
        diff = sa[idx].sum(1) / ca[idx].sum(1) - sb[idx].sum(1) / cb[idx].sum(1)
    diff = diff[~np.isnan(diff)]
    point = sa.sum() / ca.sum() - sb.sum() / cb.sum()
    p = min(1.0, 2 * min(float((diff <= 0).mean()), float((diff >= 0).mean())))
    return {"point_difference": float(point), "ci_low": float(np.percentile(diff, 2.5)),
            "ci_high": float(np.percentile(diff, 97.5)), "p_two_sided_vs_zero": p, "block_days": block_days}
