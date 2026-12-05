"""Project Alpha Phase 3 WP16: signal effectiveness and return distributions, independent of stop/target.

Implements exactly the comparisons frozen in ALPHA_PHASE3_FROZEN_COMPARISONS.md. Writes
ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv, alpha_phase0a/output_gate_d/wp16.json and wp16_a3_signals.csv.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import block_bootstrap as bb  # noqa: E402
import frozen_phase3 as FZ  # noqa: E402
import multiple_testing as mt  # noqa: E402
import signal_returns as sr  # noqa: E402

OUT = HERE / "output_gate_d"
PERIODS = ("development", "validation")
QUANTILES = (1, 5, 10, 25, 50, 75, 90, 95, 99)


def rows_of(dates, vals):
    return [{"bar_close_utc": d, "v": float(v)} for d, v in zip(dates, vals) if v == v]


def mbb(dates, vals, block=FZ.BOOTSTRAP_BLOCK_DAYS):
    return bb.mbb_mean_summary(rows_of(dates, vals), "v", block, FZ.BOOTSTRAP_RESAMPLES, FZ.SEED)


def skew(x):
    x = np.asarray(x, float)
    s = x.std()
    return float(((x - x.mean()) ** 3).mean() / s ** 3) if s > 0 else 0.0


def describe(dates, vals, accuracy_dates=None):
    v = np.asarray([x for x in vals if x == x], float)
    d = [dd for dd, x in zip(dates, vals) if x == x]
    if len(v) < 5:
        return {"n": int(len(v))}
    wins, losses = v[v > 0], -v[v < 0]
    out = {"n": int(len(v)), "mean": float(v.mean()), "median": float(np.median(v)), "sd": float(v.std(ddof=1)), "skew": skew(v),
           **{f"q{q:02d}": float(np.percentile(v, q)) for q in QUANTILES},
           "accuracy": float((v > 0).mean()), "mean_win": float(wins.mean()) if len(wins) else None,
           "mean_loss_abs": float(losses.mean()) if len(losses) else None}
    out["payoff_ratio"] = (out["mean_win"] / out["mean_loss_abs"]) if out["mean_win"] and out["mean_loss_abs"] else None
    out["breakeven_accuracy"] = 1 / (1 + out["payoff_ratio"]) if out["payoff_ratio"] else None
    m = mbb(d, v)
    out.update({"mean_ci_low": m["ci_low"], "mean_ci_high": m["ci_high"], "mean_p_vs_zero": m["p_two_sided_vs_zero"],
                "effective_sample_size": m["effective_sample_size"], "n_day_clusters": m["n_day_clusters_nonempty"]})
    a = mbb(d, (v > 0).astype(float))
    out.update({"accuracy_ci_low": a["ci_low"], "accuracy_ci_high": a["ci_high"], "accuracy_p_vs_0.5": None})
    # accuracy vs 0.5: bootstrap distribution of (acc - 0.5) via the same blocks
    ind = rows_of(d, (v > 0).astype(float) - 0.5)
    out["accuracy_p_vs_0.5"] = bb.mbb_mean_summary(ind, "v", FZ.BOOTSTRAP_BLOCK_DAYS, FZ.BOOTSTRAP_RESAMPLES, FZ.SEED)["p_two_sided_vs_zero"]
    return out


def benchmark_e(a3: pd.DataFrame, markets: dict) -> pd.DataFrame:
    """Per A3 signal: mean over K seeded random same-pair/same-period/same-direction entries, for each horizon/unit."""
    rng = np.random.default_rng(FZ.SEED)
    K = FZ.BENCHMARK_E_DRAWS_PER_SIGNAL
    cols = {f"E_{u}_{h}": np.full(len(a3), np.nan) for h in FZ.HORIZONS_HOURS for u in ("r", "atr", "pips", "acc")}
    n_cand = {}
    for period, (ps, pe) in sr.PERIOD_BOUNDS.items():
        for pair in sr.PAIRS:
            idx_sig = np.nonzero(((a3["period"] == period) & (a3["pair"] == pair) & a3["eligible"]).to_numpy())[0]
            cand = sr.candidate_bars(markets[pair], ps, pe)
            n_cand[(period, pair)] = len(cand)
            if len(cand) == 0 or len(idx_sig) == 0:
                continue
            t_c, entry_c, atr_c = cand["t_ns"].to_numpy(), cand["close"].to_numpy(float), cand["atr"].to_numpy(float)
            risk_c = np.array([sr.risk_distance(pair, x) for x in atr_c])
            diff_c = {h: markets[pair].horizon_price(t_c, h) - entry_c for h in FZ.HORIZONS_HOURS}
            for i in idx_sig:
                pick = rng.integers(0, len(cand), size=K)
                sgn = a3["sign"].iat[i]
                for h in FZ.HORIZONS_HOURS:
                    d = sgn * diff_c[h][pick]
                    ok = ~np.isnan(d)
                    if ok.sum() == 0:
                        continue
                    cols[f"E_r_{h}"][i] = (d[ok] / risk_c[pick][ok]).mean()
                    cols[f"E_atr_{h}"][i] = (d[ok] / atr_c[pick][ok]).mean()
                    cols[f"E_pips_{h}"][i] = (d[ok] / sr.PIP[pair]).mean()
                    cols[f"E_acc_{h}"][i] = (d[ok] > 0).mean()
    for k, v in cols.items():
        a3[k] = v
    a3.attrs["E_candidates"] = {f"{p}|{q}": n for (p, q), n in n_cand.items()}
    return a3


def main():
    markets = sr.load_markets()
    df = sr.population_from_signals(markets, sr.a3_signals())
    df = sr.add_signed(df)                                         # A3 signed returns
    df["Dsign"] = df["ma_dir"].astype(float)
    df = sr.add_signed(df.assign(sign_D=df["Dsign"]), "sign_D", prefix="D_")
    df = benchmark_e(df, markets)
    pop = df[df["eligible"]].copy()
    res = {"population": {p: {"signals_in_period": int((df["period"] == p).sum()), "eligible": int(((df["period"] == p) & df["eligible"]).sum()),
                              "missed_entry": int(((df["period"] == p) & ~df["eligible"]).sum())} for p in PERIODS},
           "E_candidate_bars": df.attrs["E_candidates"]}

    # ---- A3 per-excursion ----
    exc = []
    for _, r in pop.iterrows():
        e = markets[r.pair].excursions(int(r.t_ns), r.direction, r.entry, r.risk)
        exc.append(e)
    exc = pd.DataFrame(exc, index=pop.index)
    pop = pop.join(exc)

    # ---- distributions ----
    table = []
    for per in PERIODS:
        g = pop[pop["period"] == per]
        d = g["bar_close_utc"].tolist()
        for h in FZ.HORIZONS_HOURS:
            for unit in ("r", "atr", "pips"):
                common = g[f"{unit}_{h}"].notna() & g[f"E_{unit}_{h}"].notna()   # identical signals for A3, D and E at this horizon
                for name, col in (("A3", f"{unit}_{h}"), ("D_trend", f"D_{unit}_{h}"), ("E_random", f"E_{unit}_{h}")):
                    row = describe(d, g[col].where(common).to_numpy())
                    if name == "E_random":   # a per-signal MEAN over draws has no 'win/loss' meaning; draw-level accuracy is in the accuracy_only rows
                        for k in ("accuracy", "accuracy_ci_low", "accuracy_ci_high", "accuracy_p_vs_0.5", "mean_win", "mean_loss_abs", "payoff_ratio", "breakeven_accuracy"):
                            row.pop(k, None)
                    table.append({"population": name, "period": per, "horizon_h": h, "unit": unit, **row})
            e_acc = g[f"E_acc_{h}"].where(g[f"r_{h}"].notna() & g[f"E_r_{h}"].notna()).to_numpy()
            table.append({"population": "E_random", "period": per, "horizon_h": h, "unit": "accuracy_only",
                          "n": int(np.isfinite(e_acc).sum()), "accuracy": float(np.nanmean(e_acc))})
    fieldnames = sorted({k for r in table for k in r}, key=lambda k: (k not in ("population", "period", "horizon_h", "unit", "n"), k))
    with open(REPO / "ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(table)
    res["distribution_rows"] = len(table)

    # ---- primary comparisons (frozen family of 6) ----
    h = FZ.PRIMARY_HORIZON_HOURS
    prim, raw_p = {}, []
    for per in PERIODS:
        g = pop[pop["period"] == per]
        a = g[g[f"r_{h}"].notna()]
        m = mbb(a["bar_close_utc"], a[f"r_{h}"])
        prim[f"A3_{'dev' if per == 'development' else 'val'}_mean_R30_vs_0"] = m
    for per, tag in (("development", "dev"), ("validation", "val")):
        g = pop[pop["period"] == per]
        for bench, col in (("E", f"E_r_{h}"), ("D", f"D_r_{h}")):
            ok = g[f"r_{h}"].notna() & g[col].notna()
            a_rows = rows_of(g.loc[ok, "bar_close_utc"], g.loc[ok, f"r_{h}"])
            b_rows = rows_of(g.loc[ok, "bar_close_utc"], g.loc[ok, col])
            d = bb.paired_day_block_difference(a_rows, b_rows, "v", FZ.BOOTSTRAP_BLOCK_DAYS, FZ.BOOTSTRAP_RESAMPLES, FZ.SEED)
            d["n_paired"] = int(ok.sum())
            d["mean_a3"], d["mean_benchmark"] = float(g.loc[ok, f"r_{h}"].mean()), float(g.loc[ok, col].mean())
            prim[f"A3_minus_{bench}_{tag}_R30"] = d
    names = list(FZ.WP16_PRIMARY_FAMILY)
    pv = [prim[n]["p_two_sided_vs_zero"] for n in names]
    holm, bh = mt.holm(pv), mt.benjamini_hochberg(pv)
    res["primary_family"] = {n: {**prim[n], "p_holm": holm[i], "q_bh": bh[i]} for i, n in enumerate(names)}

    # ---- block-length sensitivity (A3 R30) ----
    res["block_sensitivity_A3_R30"] = {}
    for per in PERIODS:
        g = pop[(pop["period"] == per) & pop[f"r_{h}"].notna()]
        res["block_sensitivity_A3_R30"][per] = bb.block_length_sensitivity(rows_of(g["bar_close_utc"], g[f"r_{h}"]), "v", FZ.BOOTSTRAP_SENSITIVITY_BLOCK_DAYS)

    # ---- costs (R at every horizon) ----
    import wp15_gate_d_baseline as base
    bands = base.cost_bands()
    res["cost_sensitivity"] = {}
    for per in PERIODS:
        g = pop[pop["period"] == per]
        res["cost_sensitivity"][per] = {}
        for hh in FZ.HORIZONS_HOURS:
            ok = g[g[f"r_{hh}"].notna()]
            row = {"gross": mbb(ok["bar_close_utc"], ok[f"r_{hh}"])}
            for name in (FZ.COST_PRIMARY,) + FZ.COST_SENSITIVITY:
                cost = ok["pair"].map(bands[name]) / ok["risk"]
                row[name] = mbb(ok["bar_close_utc"], ok[f"r_{hh}"] - cost)
            res["cost_sensitivity"][per][hh] = row

    # ---- excursions (A3) ----
    res["excursions"] = {}
    for per in PERIODS:
        g = pop[(pop["period"] == per) & ~pop["window_has_unexplained_gap"].astype(bool)]
        res["excursions"][per] = {
            "n": int(len(g)), "n_excluded_unexplained_gap": int(((pop["period"] == per) & pop["window_has_unexplained_gap"].astype(bool)).sum()),
            **{k: {f"q{q:02d}": float(np.percentile(g[k], q)) for q in (10, 25, 50, 75, 90)} | {"mean": float(g[k].mean())}
               for k in ("mfe_r", "mae_r", "time_to_mfe_h", "time_to_mae_h")},
            "share_mfe_gt_mae": float((g["mfe_r"] > g["mae_r"]).mean()),
            "median_mfe_minus_mae_r": float((g["mfe_r"] - g["mae_r"]).median()),
            "share_time_to_mfe_before_mae": float((g["time_to_mfe_h"] < g["time_to_mae_h"]).mean()),
        }
    # Is MFE>MAE informative? the same statistic for the E benchmark isn't computed per draw; report A3 only.

    # ---- asymmetry summary at every horizon ----
    res["asymmetry"] = {per: {hh: {k: v for k, v in describe(pop[pop['period'] == per]['bar_close_utc'].tolist(), pop[pop['period'] == per][f'r_{hh}'].to_numpy()).items()
                                  if k in ("n", "accuracy", "accuracy_ci_low", "accuracy_ci_high", "accuracy_p_vs_0.5", "mean", "median", "mean_win", "mean_loss_abs",
                                           "payoff_ratio", "breakeven_accuracy", "skew", "q05", "q95", "mean_ci_low", "mean_ci_high")}
                              for hh in FZ.HORIZONS_HOURS} for per in PERIODS}

    # ---- per-signal output ----
    keep = ["pair", "bar_close_utc", "period", "direction", "entry", "atr", "risk", "risk_pips", "tech_score", "ma_dir"] + \
           [c for h2 in FZ.HORIZONS_HOURS for c in (f"r_{h2}", f"atr_{h2}", f"pips_{h2}", f"D_r_{h2}", f"E_r_{h2}")] + \
           ["mfe_r", "mae_r", "time_to_mfe_h", "time_to_mae_h", "window_has_unexplained_gap"]
    pop[keep].to_csv(OUT / "wp16_a3_signals.csv", index=False)
    (OUT / "wp16.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps({"population": res["population"], "primary_family": {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()
                                                                              if kk in ("point_estimate", "point_difference", "ci_low", "ci_high", "p_two_sided_vs_zero", "p_holm", "effective_sample_size", "n_trades", "n_paired")}
                                                                          for k, v in res["primary_family"].items()}}, indent=1))


if __name__ == "__main__":
    main()
