"""Dependence-aware, null-centred paired inference (amendment 2) and the horizon-dependent block rule (amendment 1).

Estimand: Delta = mean_i d_i, d_i = gross R_i - benchmark e_i (paired by signal). Signals are pooled on a calendar-day axis (all pairs share the
axis, so common market shocks are preserved inside a block). A circular moving-block bootstrap of day blocks of length L resamples (sum, count) pairs
and uses the ratio estimator.
  * Test:  centre d_i -> d_i - dbar (removes the effect, keeps variance, clustering and dependence), resample the centred series with the same block
           indices, p = (1 + #{|T*_c| >= |dbar|}) / (B + 1). This is a test of H0: mean d = 0; it never compares overlapping marginal intervals.
  * CI:    percentile interval of the UNcentred bootstrap distribution (reported, not used for the test).
  * ESS:   s_d^2 / Var_boot(T*), the variance-ratio; distinct from the number of signals or of day clusters.
Degenerate cases return explicit statuses and p = NaN (never 0 or 1 by accident).
"""
from __future__ import annotations

import math
from typing import Dict, Iterable, List, Optional, Sequence

import numpy as np

PRIMARY_SEED = 20261206
PRIMARY_RESAMPLES = 10_000
BASE_SENSITIVITY = (1, 2, 3, 5, 10, 20)
MIN_N = 5
CONF = 0.95


def block_length(horizon_trading_days: Optional[int]) -> int:
    """L = max(5, ceil(1.4 * H)) calendar days for a horizon of H trading days (7 for H=5, 14 for H=10, 5 for intraday)."""
    if not horizon_trading_days:
        return 5
    return max(5, int(math.ceil(1.4 * horizon_trading_days)))


def sensitivity_lengths(primary: int) -> List[int]:
    return sorted(set(BASE_SENSITIVITY) | {primary, 2 * primary, 3 * primary})


def day_sums(day_index: np.ndarray, values: np.ndarray, span: Optional[int] = None):
    day_index = np.asarray(day_index, dtype=int)
    n_days = int(span if span is not None else day_index.max() + 1)
    s = np.bincount(day_index, weights=values, minlength=n_days).astype(float)
    c = np.bincount(day_index, minlength=n_days).astype(float)
    return s, c


def _block_idx(D: int, L: int, b: int, rng: np.random.Generator) -> np.ndarray:
    m = int(math.ceil(D / L))
    starts = rng.integers(0, D, size=(b, m))
    return ((starts[:, :, None] + np.arange(L)[None, None, :]).reshape(b, m * L)[:, :D]) % D


def paired_block_test(day_index: Sequence[int], d: Sequence[float], block_days: int, n_resamples: int = PRIMARY_RESAMPLES,
                      seed: int = PRIMARY_SEED, chunk: int = 2000) -> Dict[str, float]:
    day_index = np.asarray(day_index, dtype=int)
    d = np.asarray(d, dtype=float)
    ok = np.isfinite(d)
    day_index, d = day_index[ok], d[ok]
    n = len(d)
    out: Dict[str, object] = {"n": n, "block_days": block_days, "status": "OK", "p_raw": float("nan"), "mean": float("nan"), "p_upper": float("nan"), "p_legacy_percentile": float("nan"),
                              "ci_low": float("nan"), "ci_high": float("nan"), "ess": float("nan"), "bootstrap_se": float("nan"),
                              "iid_se": float("nan"), "design_effect": float("nan"), "n_day_clusters": 0, "span_days": 0, "n_resamples": 0}
    if n < MIN_N:
        out["status"] = "INSUFFICIENT_N"
        return out
    day_index = day_index - day_index.min()
    D = int(day_index.max()) + 1
    mean = float(d.mean())
    s2 = float(d.var(ddof=1))
    out.update({"mean": mean, "n_day_clusters": int(len(np.unique(day_index))), "span_days": D, "iid_se": math.sqrt(s2 / n) if s2 > 0 else 0.0})
    if s2 <= 1e-20 * max(1.0, mean * mean):               # floating-point 'zero' variance of a constant series
        out["status"] = "DEGENERATE_CONSTANT"
        return out
    L = max(1, min(block_days, D))
    S, N = day_sums(day_index, d, D)
    Sc = S - mean * N
    rng = np.random.default_rng(seed)
    t_all, tc_all = [], []
    done = 0
    while done < n_resamples:
        b = min(chunk, n_resamples - done)
        idx = _block_idx(D, L, b, rng)
        cnt = N[idx].sum(axis=1)
        good = cnt > 0
        t_all.append(S[idx].sum(axis=1)[good] / cnt[good])
        tc_all.append(Sc[idx].sum(axis=1)[good] / cnt[good])
        done += b
    t, tc = np.concatenate(t_all), np.concatenate(tc_all)
    var_b = float(t.var(ddof=1))
    if var_b <= 1e-18 * s2:                                  # one day-cluster / identical resamples: no bootstrap variance
        out["status"] = "DEGENERATE_NO_BOOTSTRAP_VARIANCE"
        return out
    alpha = 1 - CONF
    out.update({"p_raw": float((1 + np.sum(np.abs(tc) >= abs(mean) - 1e-15)) / (len(tc) + 1)),
                "p_upper": float((1 + np.sum(tc >= mean - 1e-15)) / (len(tc) + 1)),      # one-sided H0: mean <= 0 (qualification direction)
                "p_legacy_percentile": float(min(1.0, 2 * min((t <= 0).mean(), (t >= 0).mean()))),   # Phase 3 CI-inversion p: reported ONLY to show why it is not used
                "ci_low": float(np.percentile(t, 100 * alpha / 2)), "ci_high": float(np.percentile(t, 100 * (1 - alpha / 2))),
                "bootstrap_se": math.sqrt(var_b), "ess": s2 / var_b, "design_effect": n * var_b / s2, "n_resamples": int(len(tc))})
    if D < 2 * L:
        out["status"] = "SPAN_SHORT_FOR_BLOCK"
    return out


def block_sensitivity(day_index, d, primary: int, n_resamples: int = PRIMARY_RESAMPLES, seed: int = PRIMARY_SEED) -> List[Dict[str, float]]:
    return [paired_block_test(day_index, d, L, n_resamples, seed) for L in sensitivity_lengths(primary)]


def is_fragile(sens: List[Dict[str, float]], primary: int) -> bool:
    """PASS_FRAGILE rule (frozen): a primary-length result whose raw p at 2L or 3L is >= 0.05 (or undefined) is flagged for management review."""
    by = {r["block_days"]: r for r in sens}
    for mult in (2, 3):
        r = by.get(mult * primary)
        if r is None or not (r["p_raw"] < 0.05):
            return True
    return False


def benchmark_mc_ratio(draw_var: Sequence[float], k_draws: int, bootstrap_se: float, n: int) -> Dict[str, float]:
    """Monte Carlo noise of benchmark expectations estimated from K draws: SE_mc(mean e) = sqrt(sum var_i / K) / n, and its variance as a fraction
    of the bootstrap variance of Delta. A ratio above 0.05 flags MC_NOISE_MATERIAL."""
    dv = np.asarray([v for v in draw_var if np.isfinite(v)], dtype=float)
    se_mc = math.sqrt(dv.sum() / k_draws) / max(n, 1) if len(dv) else float("nan")
    ratio = (se_mc ** 2) / (bootstrap_se ** 2) if bootstrap_se and np.isfinite(se_mc) and bootstrap_se > 0 else float("nan")
    return {"benchmark_mc_se": se_mc, "mc_variance_share": ratio, "mc_noise_material": bool(np.isfinite(ratio) and ratio > 0.05)}


def holm_adjust(pvals: Sequence[float]) -> List[float]:
    import multiple_testing as mt
    clean = [1.0 if (p is None or not np.isfinite(p)) else float(p) for p in pvals]
    return mt.holm(clean)


def bh_adjust(pvals: Sequence[float]) -> List[float]:
    import multiple_testing as mt
    clean = [1.0 if (p is None or not np.isfinite(p)) else float(p) for p in pvals]
    return mt.benjamini_hochberg(clean)
