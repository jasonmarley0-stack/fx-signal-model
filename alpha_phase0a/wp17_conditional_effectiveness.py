"""Project Alpha Phase 3 WP17: conditional signal effectiveness (frozen definitions only).

Discovery is on DEVELOPMENT evidence. Validation evidence is examined, once, only for levels that survive the frozen
Holm correction in development. Writes ALPHA_CONDITIONAL_EFFECTIVENESS_RESULTS.csv and output_gate_d/wp17.json.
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
from spreads import SPREADS  # noqa: E402
from strategies.indicators import ema  # noqa: E402

OUT = HERE / "output_gate_d"
H = FZ.PRIMARY_HORIZON_HOURS
SLOT_NAMES = {22: "slot_22_rollover_asia_open", 2: "slot_02_asia", 6: "slot_06_asia_london_open", 10: "slot_10_london",
              14: "slot_14_london_ny_overlap", 18: "slot_18_new_york"}


def add_features(df: pd.DataFrame, markets: dict) -> pd.DataFrame:
    """All features use only H4 bars up to and including the deciding bar (closed at the decision instant)."""
    feats = []
    for pair, g in df.groupby("pair"):
        h4 = markets[pair].h4.copy()
        h4["atr_pct"] = h4["atr"] / h4["close"]
        n = FZ.WP17_VOL_LOOKBACK_BARS
        vals = h4["atr_pct"].to_numpy()
        rank = np.full(len(h4), np.nan)
        for i in range(n, len(h4)):
            prev = vals[i - n:i]
            rank[i] = (prev < vals[i]).mean()
        h4["vol_rank"] = rank
        h4["ema_gap_atr"] = (ema(h4["close"], 20) - ema(h4["close"], 50)).abs() / h4["atr"]
        h4["ret_20"] = h4["close"] - h4["close"].shift(FZ.WP17_TREND_ALIGNMENT_BARS)
        h4["ret_6"] = h4["close"] - h4["close"].shift(FZ.WP17_MOMENTUM_BARS)
        bar_open = pd.to_datetime(g["t_ns"].to_numpy() - 4 * sr.NS_H, utc=True)
        sub = h4.reindex(bar_open)
        f = pd.DataFrame({"vol_rank": sub["vol_rank"].to_numpy(), "ema_gap_atr": sub["ema_gap_atr"].to_numpy(),
                          "ret_20": sub["ret_20"].to_numpy(), "ret_6": sub["ret_6"].to_numpy()}, index=g.index)
        feats.append(f)
    df = df.join(pd.concat(feats))
    t = pd.to_datetime(df["t_ns"], utc=True)
    assert set(t.dt.hour.unique()) <= {21, 22, 1, 2, 5, 6, 9, 10, 13, 14, 17, 18}, "unexpected H4 close hour"
    df["slot"] = [SLOT_NAMES[(((h + 1) // 4) * 4 + 2) % 24] for h in t.dt.hour]
    df["abs_tech"] = df["tech_score"].abs()
    df["spread_to_atr"] = [SPREADS[p] / a for p, a in zip(df["pair"], df["atr"])]
    df["dow"] = t.dt.day_name().to_numpy()
    df["year"] = t.dt.year.astype(str).to_numpy()
    df["trend_align20"] = np.where(df["ret_20"] == 0, "flat", np.where(np.sign(df["ret_20"]) == df["sign"], "aligned", "opposed"))
    df["momentum6"] = np.where(df["ret_6"] == 0, "flat", np.where(np.sign(df["ret_6"]) == df["sign"], "aligned", "opposed"))
    df.loc[df["ret_20"].isna(), "trend_align20"] = "unavailable"
    df.loc[df["ret_6"].isna(), "momentum6"] = "unavailable"
    return df


def tercile_labels(series: pd.Series, cuts: tuple[float, float]) -> pd.Series:
    out = pd.Series("unavailable", index=series.index, dtype=object)
    ok = series.notna()
    out[ok & (series <= cuts[0])] = "low"
    out[ok & (series > cuts[0]) & (series <= cuts[1])] = "mid"
    out[ok & (series > cuts[1])] = "high"
    return out


def build_levels(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    dev = df[df["period"] == "development"]
    cuts = {}
    for name, col in (("tech_score_magnitude", "abs_tech"), ("trend_strength", "ema_gap_atr"), ("spread_to_atr", "spread_to_atr")):
        v = dev[col].dropna().to_numpy()
        cuts[name] = tuple(float(np.percentile(v, q)) for q in FZ.WP17_TERCILE_PERCENTILES)
    df = df.copy()
    df["L_pair"] = df["pair"]
    df["L_direction"] = df["direction"]
    df["L_tech_score_magnitude"] = tercile_labels(df["abs_tech"], cuts["tech_score_magnitude"])
    df["L_session_slot"] = df["slot"]
    df["L_volatility_regime"] = tercile_labels(df["vol_rank"], (1 / 3, 2 / 3))
    df["L_trend_strength"] = tercile_labels(df["ema_gap_atr"], cuts["trend_strength"])
    df["L_trend_alignment_20bar"] = df["trend_align20"]
    df["L_momentum_6bar"] = df["momentum6"]
    df["L_spread_to_atr"] = tercile_labels(df["spread_to_atr"], cuts["spread_to_atr"])
    df["L_day_of_week"] = df["dow"]
    df["L_calendar_year"] = df["year"]
    return df, cuts


def level_stats(g: pd.DataFrame) -> dict:
    rows = [{"bar_close_utc": d, "v": float(v)} for d, v in zip(g["bar_close_utc"], g[f"r_{H}"])]
    out = {"n": int(len(g))}
    if len(g) >= 10:   # below 10 trades no interval/p-value is reported at all
        m = bb.mbb_mean_summary(rows, "v", FZ.BOOTSTRAP_BLOCK_DAYS, FZ.BOOTSTRAP_RESAMPLES, FZ.SEED)
        out.update({"mean_r30": m["point_estimate"], "ci_low": m["ci_low"], "ci_high": m["ci_high"], "p_two_sided": m["p_two_sided_vs_zero"],
                    "n_day_clusters": m["n_day_clusters_nonempty"], "effective_sample_size": m["effective_sample_size"],
                    "accuracy_30h": float((g[f"r_{H}"] > 0).mean()), "median_r30": float(g[f"r_{H}"].median())})
    return out


def main():
    markets = sr.load_markets()
    pop = sr.population_from_signals(markets, sr.a3_signals())
    pop = sr.add_signed(pop)
    pop = pop[pop["eligible"] & pop[f"r_{H}"].notna()].copy()
    pop = add_features(pop, markets)
    pop, cuts = build_levels(pop)

    dims = [d for d in FZ.WP17_DIMENSIONS]
    rows = []
    for d in dims:
        col = f"L_{d}"
        for lvl in sorted(pop[col].unique()):
            g = pop[(pop["period"] == "development") & (pop[col] == lvl)]
            st = level_stats(g)
            tested = (d not in FZ.WP17_DESCRIPTIVE_ONLY_DIMENSIONS and lvl != "unavailable" and st["n"] >= FZ.WP17_MIN_TRADES_PER_LEVEL
                      and st.get("n_day_clusters", 0) >= FZ.WP17_MIN_DAY_CLUSTERS_PER_LEVEL)
            status = ("tested_in_family" if tested else "descriptive_only_dimension" if d in FZ.WP17_DESCRIPTIVE_ONLY_DIMENSIONS
                      else "exploratory_small_sample_or_unavailable")
            rows.append({"dimension": d, "level": lvl, "period": "development", "status": status, **st})
    fam = [r for r in rows if r["status"] == "tested_in_family"]
    holm, bh = mt.holm([r["p_two_sided"] for r in fam]), mt.benjamini_hochberg([r["p_two_sided"] for r in fam])
    for r, h_, q in zip(fam, holm, bh):
        r["p_holm"], r["q_bh"] = h_, q
    survivors = [r for r in fam if r["p_holm"] < FZ.ALPHA]

    # confirmation (validation examined ONLY for dev survivors)
    conf = []
    for s in survivors:
        g = pop[(pop["period"] == "validation") & (pop[f"L_{s['dimension']}"] == s["level"])]
        conf.append({"dimension": s["dimension"], "level": s["level"], "period": "validation", "status": "confirmation_of_dev_survivor", **level_stats(g)})
    if conf:
        hp = mt.holm([c["p_two_sided"] for c in conf])
        for c, p in zip(conf, hp):
            c["p_holm"] = p
            c["same_sign_as_dev"] = np.sign(c["mean_r30"]) == np.sign(next(r["mean_r30"] for r in survivors if r["dimension"] == c["dimension"] and r["level"] == c["level"]))
    rows += conf

    fieldnames = ["dimension", "level", "period", "status", "n", "n_day_clusters", "mean_r30", "ci_low", "ci_high", "median_r30", "accuracy_30h",
                  "effective_sample_size", "p_two_sided", "p_holm", "q_bh", "same_sign_as_dev"]
    with open(REPO / "ALPHA_CONDITIONAL_EFFECTIVENESS_RESULTS.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    p_un = np.array([r["p_two_sided"] for r in fam])
    summary = {"family_size": len(fam), "n_levels_total_development": len([r for r in rows if r["period"] == "development"]),
               "unadjusted_p_lt_0.05_observed": int((p_un < 0.05).sum()), "unadjusted_p_lt_0.05_expected_under_null": 0.05 * len(fam),
               "min_unadjusted_p": float(p_un.min()), "min_holm_p": float(min(r["p_holm"] for r in fam)),
               "min_bh_q": float(min(r["q_bh"] for r in fam)),
               "n_dev_survivors_after_holm": len(survivors), "survivors": [(s["dimension"], s["level"]) for s in survivors],
               "tercile_cut_points_from_development": cuts,
               "best_and_worst_unadjusted_levels_EXPLORATORY": {
                   "lowest_p": sorted(fam, key=lambda r: r["p_two_sided"])[:3], "highest_mean": sorted(fam, key=lambda r: -r["mean_r30"])[:3],
                   "lowest_mean": sorted(fam, key=lambda r: r["mean_r30"])[:3]},
               "validation_examined_levels": len(conf),
               "level_counts_by_dimension": {d: {r["level"]: r["n"] for r in rows if r["dimension"] == d and r["period"] == "development"} for d in dims}}
    (OUT / "wp17.json").write_text(json.dumps(summary, indent=2, default=str))
    print(json.dumps({k: v for k, v in summary.items() if k not in ("best_and_worst_unadjusted_levels_EXPLORATORY", "level_counts_by_dimension")}, indent=1, default=str))


if __name__ == "__main__":
    main()
