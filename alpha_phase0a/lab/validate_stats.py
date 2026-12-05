"""Simulation validation of the Stage 1 / Stage 4 statistical method (amendments 2 and 3). Run from the repo root:

    .venv/bin/python -m alpha_phase0a.lab.validate_stats --reps 1000 --out alpha_phase0a/lab/results/stat_validation.json

Every simulation is synthetic (no market data). Quantities estimated: size (rejection rate under H0) of the null-centred paired block bootstrap
at the frozen block rule and at wrong block lengths, against the legacy Phase 3 percentile p-value; power at several effect sizes; and the size
of the 'single final evaluation at the first month with ESS >= target' procedure against naive peeking."""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path
from typing import Dict, List

import numpy as np

from . import stats

PAIRS = 7
DAYS = 1300


def simulate_returns(rng, days, phi, lam):
    f = rng.standard_normal(days)
    e = rng.standard_normal((PAIRS, days))
    shock = lam * f[None, :] + math.sqrt(1 - lam ** 2) * e
    r = np.zeros_like(shock)
    for t in range(days):
        r[:, t] = shock[:, t] + (phi * r[:, t - 1] if t else 0.0)
    return r / r.std()                                      # unit daily vol


def forward_sums(r, h):
    c = np.cumsum(r, axis=1)
    out = np.full_like(r, np.nan)
    out[:, :-h] = c[:, h:] - c[:, :-h]                      # sum of the h returns after day t
    return out


def one_rep(rng, h, phi, lam, q, rho, n_draws=100, persist=0.0):
    """One synthetic Stage 1 comparison. rho = 0 -> H0 (random directions); rho > 0 -> directions correlated with the forward return."""
    r = simulate_returns(rng, DAYS, phi, lam)
    F = forward_sums(r, h)
    D = 2.0 * 1.5                                           # R unit: 3 daily-vol units (constant; scale is irrelevant to size)
    sig_days, sig_pair, d_list, days_idx = [], [], [], []
    last = np.full(PAIRS, -10)
    g = np.zeros(DAYS)                                       # persistent COMMON direction process (trend-type signals agree across pairs and days)
    for t in range(1, DAYS):
        g[t] = persist * g[t - 1] + rng.standard_normal()
    for t in range(70, DAYS - h - 1):
        if t % 5 == 4:                                      # Monday-Thursday style decision calendar (skip every 5th)
            continue
        fire = (rng.random(PAIRS) < q) & (t - last >= h)
        for p in np.nonzero(fire)[0]:
            last[p] = t
            fwd = F[p, t]
            z = rng.standard_normal()
            base = (g[t] if persist > 0 and rng.random() > 0.2 else z)
            direction = 1.0 if (rho * fwd / math.sqrt(h) + math.sqrt(1 - rho ** 2) * base) >= 0 else -1.0
            pool = F[p, 70:DAYS - h - 1]
            e = direction * pool[rng.integers(0, len(pool), size=n_draws)].mean() / D
            d_list.append(direction * fwd / D - e)
            days_idx.append(t)
    return np.array(days_idx), np.array(d_list)


def size_power(h, phi, lam, q, rho, reps, B, seed, lengths, persist=0.0):
    rng = np.random.default_rng(seed)
    primary = stats.block_length(h)
    meths = {f"null_centred_L{L}": L for L in lengths}
    rej = {k: 0 for k in meths}
    rej["legacy_percentile_p_at_primary"] = 0
    rej["null_centred_primary_L"] = 0
    ns, means, ess = [], [], []
    for i in range(reps):
        days, d = one_rep(rng, h, phi, lam, q, rho, persist=persist)
        ns.append(len(d))
        means.append(d.mean())
        base = stats.paired_block_test(days, d, primary, B, seed + i)
        ess.append(base["ess"])
        rej["null_centred_primary_L"] += base["p_raw"] < 0.05
        rej["legacy_percentile_p_at_primary"] += base["p_legacy_percentile"] < 0.05
        for k, L in meths.items():
            r = base if L == primary else stats.paired_block_test(days, d, L, B, seed + i)
            rej[k] += r["p_raw"] < 0.05
    se = lambda x: math.sqrt(max(x * (1 - x), 1e-12) / reps)
    return {"h": h, "phi": phi, "lam": lam, "q": q, "rho": rho, "direction_persistence": persist, "reps": reps, "B": B, "primary_block": primary, "mean_n_signals": float(np.mean(ns)),
            "mean_delta": float(np.mean(means)), "median_ess": float(np.nanmedian(ess)),
            "rejection_rate_alpha_0.05": {k: round(v / reps, 4) for k, v in rej.items()},
            "monte_carlo_se_at_0.05": round(se(0.05), 4)}


def stopping_rep(rng, months, trades_per_month, target_ess, B, phi_g=0.2, shift=0.0, skew=False):
    """A prospective stream: trade R_i = shift + 0.5 g_day + 0.87 e_i with AR(1) day factor g and a two-state volatility regime independent of the mean.
    Returns (rejected_at_single_final_look, rejected_by_any_monthly_peek, month_of_final_look or None)."""
    n = months * trades_per_month
    days = np.sort(rng.integers(0, months * 30, size=n))
    g = np.zeros(months * 30)
    for t in range(1, len(g)):
        g[t] = phi_g * g[t - 1] + rng.standard_normal() * math.sqrt(1 - phi_g ** 2)
    vol = np.where(rng.random(months * 30) < 0.5, 0.7, 1.3)
    z = rng.standard_normal(n)
    if skew:                                                # mean-zero right-skewed lognormal noise: sample variance and sample mean are positively related
        z = (np.exp(0.8 * z) - math.exp(0.32)) / math.sqrt((math.exp(0.64) - 1) * math.exp(0.64))
    R = shift + (0.5 * g[days] + 0.87 * z) * vol[days]
    final = None
    peek = False
    for m in range(6, months + 1):
        k = int(np.searchsorted(days, m * 30))
        if k < 30:
            continue
        r = stats.paired_block_test(days[:k], R[:k], 7, B, 1000 + m)
        if r["p_upper"] < 0.05:
            peek = True
        if final is None and r["ess"] >= target_ess:
            final = (m, r["p_upper"] < 0.05)
    return (final[1] if final else None), peek, (final[0] if final else None)


def stopping_study(reps, B, seed, target_ess=250, months=60, tpm=14):
    rng = np.random.default_rng(seed)
    res = {"null": [], "null_skewed": [], "effect": []}
    for kind, shift, skew in (("null", 0.0, False), ("null_skewed", 0.0, True), ("effect", 0.12, False)):
        for _ in range(reps):
            res[kind].append(stopping_rep(rng, months, tpm, target_ess, B, shift=shift, skew=skew))
    out = {"target_ess": target_ess, "months": months, "trades_per_month": tpm, "reps": reps, "B": B, "note": "target ESS 250 (not 500) so that the stopping month varies inside the 60-month horizon at 14 trades per month; the logic (single look at the first month with ESS >= target vs looking every month from month 6) is identical"}
    for kind in res:
        done = [x for x in res[kind] if x[0] is not None]
        out[kind] = {"share_reaching_target": round(len(done) / reps, 3), "single_final_look_rejection_rate": round(float(np.mean([x[0] for x in done])) if done else float("nan"), 4),
                     "naive_monthly_peeking_rejection_rate": round(float(np.mean([x[1] for x in res[kind]])), 4), "median_month_of_final_look": float(np.median([x[2] for x in done])) if done else None}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--B", type=int, default=999)
    ap.add_argument("--stop-reps", type=int, default=300)
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--out", default="alpha_phase0a/lab/results/stat_validation.json")
    ap.add_argument("--only-stopping", action="store_true")
    ap.add_argument("--only-persist", action="store_true", help="run only the persistent-common-direction stress scenarios")
    a = ap.parse_args()
    t0 = time.time()
    scen = [("iid_overlap_h5", 5, 0.0, 0.0, 0.035), ("ar1_factor_h5", 5, 0.2, 0.6, 0.035), ("ar1_factor_h10", 10, 0.2, 0.6, 0.02), ("iid_h10", 10, 0.0, 0.0, 0.02),
            ("ar1_factor_h10_n150", 10, 0.2, 0.6, 0.012)]
    out: Dict[str, object] = {"seed": a.seed, "reps": a.reps, "B": a.B, "size": [], "power": []}
    if a.only_stopping:
        out["stopping"] = stopping_study(a.stop_reps, 199, a.seed + 5)
        print(json.dumps(out["stopping"]), flush=True)
        p = Path(a.out); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        return
    if a.only_persist:
        for name, h, phi, lam, q in (("persist_dir_factor_h5", 5, 0.2, 0.6, 0.035), ("persist_dir_factor_h10", 10, 0.2, 0.6, 0.02), ("persist_dir_factor_h10_n150", 10, 0.2, 0.8, 0.012)):
            L = stats.block_length(h)
            r = size_power(h, phi, lam, q, 0.0, a.reps, a.B, a.seed + 9, sorted({1, 3, 5, L, 2 * L, 3 * L}), persist=0.95)
            r["name"] = name
            out["size"].append(r)
            print(name, r["rejection_rate_alpha_0.05"], "n~", round(r["mean_n_signals"]), flush=True)
        p = Path(a.out); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        return
    for name, h, phi, lam, q in scen:
        L = stats.block_length(h)
        lens = sorted({1, 5, L, 2 * L})
        r = size_power(h, phi, lam, q, 0.0, a.reps, a.B, a.seed, lens)
        r["name"] = name
        out["size"].append(r)
        print(name, r["rejection_rate_alpha_0.05"], "n~", round(r["mean_n_signals"]), round(time.time() - t0), "s", flush=True)
    for rho in (0.10, 0.20, 0.30):
        r = size_power(10, 0.2, 0.6, 0.02, rho, max(200, a.reps // 3), a.B, a.seed + 77, [stats.block_length(10)])
        r["name"] = f"power_rho_{rho}"
        out["power"].append(r)
        print(r["name"], r["rejection_rate_alpha_0.05"], "mean delta", round(r["mean_delta"], 4), flush=True)
    out["stopping"] = stopping_study(a.stop_reps, 199, a.seed + 5)
    print("stopping", out["stopping"], flush=True)
    out["runtime_seconds"] = round(time.time() - t0)
    p = Path(a.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
