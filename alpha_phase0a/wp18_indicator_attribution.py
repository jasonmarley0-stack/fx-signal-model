"""Project Alpha Phase 3 WP18: technical-indicator attribution (frozen variants only; DEVELOPMENT evidence only
unless a variant passes the frozen credible-candidate rule, in which case that variant alone is evaluated once on
validation evidence). Writes ALPHA_INDICATOR_COMPARISON_RESULTS.csv and output_gate_d/wp18.json.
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
sys.path.insert(0, str(REPO / "src"))
import block_bootstrap as bb  # noqa: E402
import frozen_phase3 as FZ  # noqa: E402
import multiple_testing as mt  # noqa: E402
import signal_returns as sr  # noqa: E402
from combiner import CONFIDENCE_MEDIUM  # noqa: E402

OUT = HERE / "output_gate_d"
H = FZ.PRIMARY_HORIZON_HOURS


def variant_score(frame: pd.DataFrame, w: dict) -> pd.Series:
    """Replicates strategies/composite.technical_score()'s combination for arbitrary weights. The ORB/trend
    disagreement dampening is applied only when both weights are non-zero (otherwise it has nothing to dampen)."""
    tech = w["orb"] * frame["orb"] + w["trend"] * frame["trend"] + w["pattern"] * frame["pattern"]
    if w["orb"] != 0 and w["trend"] != 0:
        disagree = (frame["orb"] != 0) & (frame["trend"] != 0) & (frame["orb"] * frame["trend"] < 0) & (frame["trend"].abs() == 1)
        tech = tech.where(~disagree, tech * 0.5)
    return tech.clip(-1.0, 1.0)


def direction_from_score(tech: float) -> str:
    """combine_signal(alpha=1.0, pestle=0.0): no veto is possible; |combined| < CONFIDENCE_MEDIUM -> no_trade."""
    if abs(tech) < CONFIDENCE_MEDIUM:
        return "no_trade"
    return "long" if tech > 0 else "short"


def fired_signals(pair: str, market: sr.Market, w: dict) -> list[dict]:
    h4 = market.h4
    tech = variant_score(h4, w)
    out, last = [], None
    for i in range(sr.WARMUP_BARS, len(h4)):
        t, a = float(tech.iat[i]), float(h4["atr"].iat[i])
        if t != t or a != a or a == 0:
            continue
        d = direction_from_score(t)
        fired = last is not None and d != last and d != "no_trade"
        last = d
        if fired:
            bar_open = h4.index[i]
            out.append({"pair": pair, "bar_close_utc": str(bar_open + pd.Timedelta(hours=4)), "direction": d, "atr": a,
                        "entry_price_substitute": float(h4["close"].iat[i]), "tech_score": t})
    return out


def mbb_ols(df: pd.DataFrame, xcols: list[str], ycol: str, n_resamples=3000, block=FZ.BOOTSTRAP_BLOCK_DAYS, seed=FZ.SEED):
    """OLS with intercept; CIs from moving-block bootstrap over calendar days of per-day X'X and X'y."""
    dates = pd.to_datetime(df["t_ns"], utc=True).dt.floor("D")
    d0 = dates.min()
    day = ((dates - d0).dt.days).to_numpy()
    D = int(day.max()) + 1
    X = np.column_stack([np.ones(len(df))] + [df[c].to_numpy(float) for c in xcols])
    y = df[ycol].to_numpy(float)
    k = X.shape[1]
    XtX, Xty = np.zeros((D, k, k)), np.zeros((D, k))
    for i in range(len(df)):
        XtX[day[i]] += np.outer(X[i], X[i])
        Xty[day[i]] += X[i] * y[i]
    beta = np.linalg.lstsq(XtX.sum(0), Xty.sum(0), rcond=None)[0]
    rng = np.random.default_rng(seed)
    L = max(1, min(block, D))
    m = int(np.ceil(D / L))
    starts = rng.integers(0, D, size=(n_resamples, m))
    idx = ((starts[:, :, None] + np.arange(L)[None, None, :]).reshape(n_resamples, m * L)[:, :D]) % D
    draws = []
    for r in range(n_resamples):
        A, b = XtX[idx[r]].sum(0), Xty[idx[r]].sum(0)
        try:
            draws.append(np.linalg.solve(A, b))
        except np.linalg.LinAlgError:
            continue
    draws = np.array(draws)
    names = ["intercept"] + xcols
    return {names[j]: {"coef": float(beta[j]), "ci_low": float(np.percentile(draws[:, j], 2.5)), "ci_high": float(np.percentile(draws[:, j], 97.5)),
                       "p_two_sided": float(min(1.0, 2 * min((draws[:, j] <= 0).mean(), (draws[:, j] >= 0).mean())))} for j in range(k)}


def component_diagnostics(markets: dict) -> dict:
    ps, pe = sr.PERIOD_BOUNDS["development"]
    frames = []
    for pair, m in markets.items():
        cand = sr.candidate_bars(m, ps, pe)             # development decision bars: warm-up passed, tradeable, 30 h window inside the period
        cand = cand.copy()
        cand["pair"] = pair
        cand["p30"] = m.horizon_price(cand["t_ns"].to_numpy(), H)
        cand["y_atr"] = (cand["p30"] - cand["close"]) / cand["atr"]
        frames.append(cand)
    bars = pd.concat(frames)
    out = {"n_development_decision_bars": int(len(bars)), "n_with_fresh_30h_price": int(bars["y_atr"].notna().sum())}
    comps = ("orb", "trend", "pattern")
    out["eligibility_nonzero_share"] = {c: float((bars[c] != 0).mean()) for c in comps}
    out["value_counts"] = {c: {str(k): int(v) for k, v in bars[c].round(2).value_counts().items()} for c in comps}
    sgn = {c: np.sign(bars[c]) for c in comps}
    pair_tab = {}
    for a, b in (("orb", "trend"), ("orb", "pattern"), ("trend", "pattern")):
        both = (sgn[a] != 0) & (sgn[b] != 0)
        pair_tab[f"{a}_vs_{b}"] = {"both_nonzero": int(both.sum()), "agree": int((both & (sgn[a] == sgn[b])).sum()),
                                   "disagree": int((both & (sgn[a] != sgn[b])).sum()),
                                   "only_first_nonzero": int(((sgn[a] != 0) & (sgn[b] == 0)).sum()),
                                   "only_second_nonzero": int(((sgn[a] == 0) & (sgn[b] != 0)).sum()),
                                   "neither": int(((sgn[a] == 0) & (sgn[b] == 0)).sum())}
    out["sign_agreement"] = pair_tab
    out["pearson_corr"] = {f"{a}~{b}": (float(np.corrcoef(bars[a], bars[b])[0, 1]) if bars[a].std() > 0 and bars[b].std() > 0 else None)
                           for a, b in (("orb", "trend"), ("orb", "pattern"), ("trend", "pattern"))}
    out["spearman_corr"] = {f"{a}~{b}": (float(bars[a].rank().corr(bars[b].rank())) if bars[a].std() > 0 and bars[b].std() > 0 else None)
                            for a, b in (("orb", "trend"), ("orb", "pattern"), ("trend", "pattern"))}
    # standalone aligned bar-level value of each component (no de-duplication; descriptive)
    ok = bars[bars["y_atr"].notna()].copy()
    ok["t_ns"] = ok["t_ns"].astype("int64")
    out["bar_level_aligned_forward_30h_atr"] = {}
    for c in comps:
        g = ok[ok[c] != 0]
        if len(g) >= 30:
            g = g.assign(aligned=np.sign(g[c]) * g["y_atr"])
            rows = [{"bar_close_utc": pd.Timestamp(t, tz="UTC").isoformat(), "v": float(v)} for t, v in zip(g["t_ns"], g["aligned"])]
            m = bb.mbb_mean_summary(rows, "v", FZ.BOOTSTRAP_BLOCK_DAYS, FZ.BOOTSTRAP_RESAMPLES, FZ.SEED)
            out["bar_level_aligned_forward_30h_atr"][c] = {k: m[k] for k in ("n_trades", "point_estimate", "ci_low", "ci_high", "p_two_sided_vs_zero", "effective_sample_size")}
        else:
            out["bar_level_aligned_forward_30h_atr"][c] = {"n_trades": int(len(g)), "note": "component (almost) never non-zero -> no estimate"}
    xcols = [c for c in comps if ok[c].std() > 0]
    out["ols_forward_30h_atr_on_components"] = {"regressors_used": xcols, "dropped_constant_regressors": [c for c in comps if c not in xcols],
                                               "n": int(len(ok)), "coefficients": mbb_ols(ok, xcols, "y_atr")}
    # pairwise partial: does pattern add information once trend is accounted for (and vice versa)? (same OLS gives this)
    return out, bars


def main():
    markets = sr.load_markets()
    diag, bars = component_diagnostics(markets)

    # ---- variants ----
    base_reproduced = sr.a3_signals()
    results, pops = {}, {}
    for name, w in FZ.WP18_VARIANTS.items():
        sigs = []
        for pair, m in markets.items():
            sigs += fired_signals(pair, m, w)
        if name == "full_canonical":
            key = lambda s: (s["pair"], s["bar_close_utc"], s["direction"])
            assert sorted(map(key, sigs)) == sorted(map(key, [{**s, "bar_close_utc": s["bar_close_utc"]} for s in base_reproduced])), \
                "full_canonical variant must reproduce the canonical A3 signal list exactly"
        df = sr.population_from_signals(markets, sigs) if sigs else pd.DataFrame()
        pops[name] = df
        results[name] = {"weights": w, "n_fired_all_periods": len(sigs)}

    full_dev = None
    tested = []
    for name, df in pops.items():
        if df.empty:
            results[name].update({"dev_n_signals": 0, "status": "no_signals_ever_fire"})
            continue
        df = sr.add_signed(df)
        pops[name] = df
        dv = df[(df["period"] == "development") & df["eligible"] & df[f"r_{H}"].notna()]
        results[name]["dev_n_signals"] = int(len(dv))
        results[name]["dev_n_eligible_any_horizon"] = int(((df["period"] == "development") & df["eligible"]).sum())
        for hh in (4, 12, 30):
            g = df[(df["period"] == "development") & df["eligible"] & df[f"r_{hh}"].notna()]
            results[name][f"dev_accuracy_{hh}h"] = float((g[f"r_{hh}"] > 0).mean()) if len(g) else None
        if len(dv) < FZ.WP18_MIN_SIGNALS_TO_TEST:
            results[name]["status"] = "fewer_than_30_signals_not_tested"
            continue
        rows = [{"bar_close_utc": d, "v": float(v)} for d, v in zip(dv["bar_close_utc"], dv[f"r_{H}"])]
        m = bb.mbb_mean_summary(rows, "v", FZ.BOOTSTRAP_BLOCK_DAYS, FZ.BOOTSTRAP_RESAMPLES, FZ.SEED)
        results[name].update({"status": "tested", "dev_mean_r30": m["point_estimate"], "dev_ci_low": m["ci_low"], "dev_ci_high": m["ci_high"],
                              "dev_p": m["p_two_sided_vs_zero"], "dev_ess": m["effective_sample_size"], "dev_day_clusters": m["n_day_clusters_nonempty"]})
        tested.append(name)
        if name == "full_canonical":
            full_dev = dv

    # variant-minus-full (paired blocks)
    for name in tested:
        if name == "full_canonical":
            continue
        dv = pops[name][(pops[name]["period"] == "development") & pops[name]["eligible"] & pops[name][f"r_{H}"].notna()]
        a = [{"bar_close_utc": d, "v": float(v)} for d, v in zip(dv["bar_close_utc"], dv[f"r_{H}"])]
        b = [{"bar_close_utc": d, "v": float(v)} for d, v in zip(full_dev["bar_close_utc"], full_dev[f"r_{H}"])]
        d = bb.paired_day_block_difference(a, b, "v", FZ.BOOTSTRAP_BLOCK_DAYS, FZ.BOOTSTRAP_RESAMPLES, FZ.SEED)
        results[name].update({"minus_full_diff": d["point_difference"], "minus_full_ci_low": d["ci_low"], "minus_full_ci_high": d["ci_high"], "minus_full_p": d["p_two_sided_vs_zero"]})

    p_mean = mt.holm([results[n]["dev_p"] for n in tested])
    p_diff_names = [n for n in tested if n != "full_canonical"]
    p_diff = mt.holm([results[n]["minus_full_p"] for n in p_diff_names]) if p_diff_names else []
    for n, p in zip(tested, p_mean):
        results[n]["dev_p_holm"] = p
    for n, p in zip(p_diff_names, p_diff):
        results[n]["minus_full_p_holm"] = p
    credible = [n for n in p_diff_names if results[n]["dev_mean_r30"] > 0 and results[n]["dev_p_holm"] < FZ.ALPHA
                and results[n]["minus_full_diff"] > 0 and results[n]["minus_full_p_holm"] < FZ.ALPHA]
    for n in tested:
        results[n]["credible_candidate"] = n in credible

    # validation: ONLY for variants passing the frozen rule
    validation = {}
    for n in credible:
        vv = pops[n][(pops[n]["period"] == "validation") & pops[n]["eligible"] & pops[n][f"r_{H}"].notna()]
        rows = [{"bar_close_utc": d, "v": float(v)} for d, v in zip(vv["bar_close_utc"], vv[f"r_{H}"])]
        validation[n] = bb.mbb_mean_summary(rows, "v", FZ.BOOTSTRAP_BLOCK_DAYS, FZ.BOOTSTRAP_RESAMPLES, FZ.SEED)

    # direction-determining frequency among canonical fired signals (development bars; LOO_zero variants)
    dd = {}
    full_w = FZ.WP18_VARIANTS["full_canonical"]
    for comp, vname in (("orb", "loo_zero_no_orb"), ("trend", "loo_zero_no_trend"), ("pattern", "loo_zero_no_pattern")):
        same, gone, flipped, n = 0, 0, 0, 0
        for pair, m in markets.items():
            full_t = variant_score(m.h4, full_w)
            loo_t = variant_score(m.h4, FZ.WP18_VARIANTS[vname])
            for s in [x for x in base_reproduced if x["pair"] == pair]:
                bo = pd.Timestamp(s["bar_open_utc"])
                if bo not in m.h4.index:
                    continue
                ts = pd.Timestamp(s["bar_close_utc"])
                if not (sr.PERIOD_BOUNDS["development"][0] <= ts.to_pydatetime() < sr.PERIOD_BOUNDS["development"][1]):
                    continue
                n += 1
                d0, d1 = direction_from_score(float(full_t.loc[bo])), direction_from_score(float(loo_t.loc[bo]))
                same += d0 == d1
                gone += d1 == "no_trade"
                flipped += (d1 not in ("no_trade", d0))
        dd[comp] = {"n_dev_fired_signals": n, "direction_unchanged_share": same / n, "signal_disappears_share": gone / n, "direction_flips_share": flipped / n}
    diag["direction_determining_among_canonical_fired_dev_signals"] = dd

    table = []
    for n, r in results.items():
        table.append({"variant": n, **{f"w_{k}": v for k, v in r["weights"].items()}, **{k: v for k, v in r.items() if k != "weights"}})
    fieldnames = sorted({k for r in table for k in r}, key=lambda k: (k != "variant", k))
    with open(REPO / "ALPHA_INDICATOR_COMPARISON_RESULTS.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(table)
    out = {"variants": results, "credible_candidates": credible, "validation_examined_variants": list(validation), "validation_results": validation,
           "diagnostics": diag, "frozen_rule": FZ.WP18_CREDIBLE_CANDIDATE_RULE}
    (OUT / "wp18.json").write_text(json.dumps(out, indent=2, default=str))
    keep = ("status", "dev_n_signals", "dev_mean_r30", "dev_ci_low", "dev_ci_high", "dev_p_holm", "minus_full_diff", "minus_full_p_holm", "dev_accuracy_30h")
    print(json.dumps({n: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in keep} for n, r in results.items()}, indent=1))
    print("credible:", credible, "| validation examined:", list(validation))


if __name__ == "__main__":
    main()
