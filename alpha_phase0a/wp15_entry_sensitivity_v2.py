"""Project Alpha Phase 3 Gate D (reconciliation point 4): entry-price substitution sensitivity, expressed
per pair in PIPS, in ATR-normalised units and in R (initial-risk units), with the effect on economic outcomes.

Scenarios (all re-anchor stop/target at the same signed distances from the new entry, exactly as the live scanner
derives them from the price it fetches at decision time, and re-run the full frozen-rule simulation from the new
entry instant):
  S0  executable open: the first real H1 open at the decision instant, instead of the H4-close substitute.
  S60 one-hour delay: the real H1 open one hour after the decision instant (a deliberate stress well beyond the
      observed 0.5-21 minute polling lags of the 14 real signals).
Plus, for the 30-day pilot window only (the only period with M5 data): realistic sub-hour polling delays, drawn
(a) uniformly from 0-30 min (the live scanner's timer) and (b) from the 14 empirical real-signal lags.
"""
from __future__ import annotations

import csv
import json
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import block_bootstrap as bb  # noqa: E402
import data_platform as dp  # noqa: E402
import economic_outcome as eo  # noqa: E402
from run_controls_v3 import simulate_trade  # noqa: E402

OUT = HERE / "output_gate_d"
SEED = 20261205
PERIODS = ("development", "validation")


def f(x):
    return float(x) if x not in (None, "") else None


def adverse(direction, new_entry, old_entry):
    return (new_entry - old_entry) if direction == "long" else (old_entry - new_entry)


def dist(vals):
    a = np.array(vals, dtype=float)
    return {"n": int(len(a)), "median_abs": float(np.median(np.abs(a))), "p90_abs": float(np.percentile(np.abs(a), 90)),
            "p95_abs": float(np.percentile(np.abs(a), 95)), "max_abs": float(np.abs(a).max()),
            "mean_signed_adverse": float(a.mean())}


def pf(rs):
    pos, neg = sum(r for r in rs if r > 0), -sum(r for r in rs if r < 0)
    return pos / neg if neg else None


def main():
    v3 = list(csv.DictReader(open(REPO / "ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv")))
    base = [r for r in v3 if r["period"] in PERIODS and r["category"] != "missed_entry" and r["entry"]]
    now = datetime.now(timezone.utc)
    h1_open = {}
    for pair in sorted({r["pair"] for r in base}):
        df = dp.query_range(pair, "H1", datetime(2021, 12, 1, tzinfo=timezone.utc), datetime(2026, 12, 5, tzinfo=timezone.utc))
        h1_open[pair] = df["open"].to_dict()

    res = {"scenario_deltas": {}, "scenario_outcomes": {}}
    scen_rows = {"S0": [], "S60": []}
    for r in base:
        pair, direction = r["pair"], r["direction"]
        entry, stop, target, risk, atr = f(r["entry"]), f(r["stop"]), f(r["target"]), f(r["risk"]), f(r["atr"])
        t0 = datetime.fromisoformat(r["bar_close_utc"]).astimezone(timezone.utc)
        for name, delay_h in (("S0", 0), ("S60", 1)):
            t = t0 + timedelta(hours=delay_h)
            key = next((k for k in h1_open[pair] if k.to_pydatetime() == t), None) if False else None
            px = h1_open[pair].get(__import__("pandas").Timestamp(t))
            row = {"pair": pair, "bar_close_utc": r["bar_close_utc"], "period": r["period"], "direction": direction,
                   "base_r": f(r["r_multiple"]), "base_category": r["category"], "risk": risk}
            if px is None:
                row.update({"new_category": "missed_entry", "new_r": None, "adverse_pips": None, "adverse_atr": None, "adverse_r": None})
                scen_rows[name].append(row)
                continue
            shift = px - entry
            sig = {"direction": direction, "entry": px, "stop": stop + shift, "target": target + shift}
            out = simulate_trade(pair, sig, t, now)
            adv = adverse(direction, px, entry)
            row.update({"new_category": out["category"], "new_r": out["r_multiple"],
                        "adverse_pips": eo.to_pips(adv, pair), "adverse_atr": adv / atr, "adverse_r": adv / risk})
            scen_rows[name].append(row)

    for name, rows in scen_rows.items():
        res["scenario_deltas"][name] = {}
        for unit in ("adverse_pips", "adverse_atr", "adverse_r"):
            res["scenario_deltas"][name][unit] = {
                "all": dist([x[unit] for x in rows if x[unit] is not None]),
                "by_pair": {p: dist([x[unit] for x in rows if x["pair"] == p and x[unit] is not None]) for p in sorted({x["pair"] for x in rows})}}
        res["scenario_outcomes"][name] = {}
        for per in PERIODS:
            rr = [x for x in scen_rows[name] if x["period"] == per]
            paired = [x for x in rr if x["base_r"] is not None and x["new_r"] is not None]
            for x in paired:
                x["d_r"] = x["new_r"] - x["base_r"]
            newr = [x["new_r"] for x in rr if x["new_r"] is not None]
            baser = [x["base_r"] for x in rr if x["base_r"] is not None]
            cat_changed = sum(1 for x in paired if x["new_category"] != x["base_category"])
            res["scenario_outcomes"][name][per] = {
                "n_base_determined": len(baser), "n_new_determined": len(newr),
                "n_new_missed_entry": sum(x["new_category"] == "missed_entry" for x in rr),
                "base": {"gross_r": sum(baser), "expectancy": float(np.mean(baser)), "profit_factor": pf(baser), "win_rate": float(np.mean([v > 0 for v in baser]))},
                "new": {"gross_r": sum(newr), "expectancy": float(np.mean(newr)), "profit_factor": pf(newr), "win_rate": float(np.mean([v > 0 for v in newr]))},
                "n_paired": len(paired), "n_category_changed": cat_changed, "share_category_changed": cat_changed / len(paired),
                "paired_delta_r": bb.mbb_mean_summary([{"bar_close_utc": x["bar_close_utc"], "d_r": x["d_r"]} for x in paired], "d_r"),
                "paired_delta_r_abs_p95": float(np.percentile([abs(x["d_r"]) for x in paired], 95)),
                "paired_delta_r_abs_max": float(max(abs(x["d_r"]) for x in paired)),
            }
    with open(OUT / "entry_sensitivity_v2_rows.csv", "w", newline="") as fh:
        rows = [{"scenario": n, **x} for n, rs in scen_rows.items() for x in rs]
        w = csv.DictWriter(fh, fieldnames=sorted({k for x in rows for k in x}))
        w.writeheader(); w.writerows(rows)

    # ---- real-signal parity deltas (real logged entry vs H4-close substitute) ----
    parity = list(csv.DictReader(open(REPO / "ALPHA_SIGNAL_PARITY_RESULTS.csv")))
    recon = {(s["pair"], s["bar_close_utc"]): s for s in csv.DictReader(open(HERE / "output_wp12" / "reproduced_signals.csv"))}
    prow = []
    for p in parity:
        s = recon.get((p["pair"], p["matched_bar_close_utc"]))
        if not s:
            continue
        direction, real, sub, atr = p["real_direction"], float(p["real_entry"]), float(p["reproduced_entry_substitute"]), float(s["atr"])
        import ast
        sl = ast.literal_eval(s["stop_loss_range"])
        stop = sl[1] if direction == "long" else sl[0]
        risk = abs(sub - stop)
        adv = adverse(direction, real, sub)  # real fill vs substitute: positive = real fill was WORSE
        prow.append({"pair": p["pair"], "logged_at": p["real_logged_at_utc"], "adverse_pips": eo.to_pips(adv, p["pair"]), "adverse_atr": adv / atr, "adverse_r": adv / risk})
    res["real_signals_vs_substitute"] = {"n": len(prow), "rows": prow,
                                         "adverse_r": dist([x["adverse_r"] for x in prow]), "adverse_pips": dist([x["adverse_pips"] for x in prow]),
                                         "adverse_atr": dist([x["adverse_atr"] for x in prow])}

    # ---- pilot-window sub-hour delays on M5 ----
    pilot_start = datetime(2026, 11, 4, tzinfo=timezone.utc)
    rng = random.Random(SEED)
    emp = [(datetime.fromisoformat(p["real_logged_at_utc"]) - datetime.fromisoformat(p["matched_bar_close_utc"])).total_seconds() for p in parity]
    prows = []
    for s in recon.values():
        t0 = datetime.fromisoformat(s["bar_close_utc"]).astimezone(timezone.utc)
        if t0 < pilot_start or not s["direction"] in ("long", "short"):
            continue
        pair, direction, atr = s["pair"], s["direction"], float(s["atr"])
        sub = float(s["entry_price_substitute"])
        sl = __import__("ast").literal_eval(s["stop_loss_range"])
        risk = abs(sub - (sl[1] if direction == "long" else sl[0]))
        m5 = dp.query_range(pair, "M5", t0, t0 + timedelta(hours=1))
        if m5.empty:
            continue
        for label, delay_s in (("uniform_0_30min", rng.uniform(0, 1800)), ("empirical_real_lag", rng.choice(emp))):
            tp = t0 + timedelta(seconds=delay_s)
            bar = m5[m5.index <= tp]
            if bar.empty:
                continue
            px = float(bar.iloc[-1]["open"])
            adv = adverse(direction, px, sub)
            prows.append({"pair": pair, "delay_model": label, "delay_s": delay_s, "adverse_pips": eo.to_pips(adv, pair), "adverse_atr": adv / atr, "adverse_r": adv / risk})
    res["pilot_m5_delay"] = {lab: {u: dist([x[u] for x in prows if x["delay_model"] == lab]) for u in ("adverse_pips", "adverse_atr", "adverse_r")}
                             for lab in ("uniform_0_30min", "empirical_real_lag")}
    res["pilot_m5_delay"]["by_pair_pips_uniform"] = {p: dist([x["adverse_pips"] for x in prows if x["delay_model"] == "uniform_0_30min" and x["pair"] == p])
                                                     for p in sorted({x["pair"] for x in prows}) if any(x["pair"] == p and x["delay_model"] == "uniform_0_30min" for x in prows)}
    (OUT / "entry_sensitivity_v2.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps({k: res[k] for k in ("scenario_deltas",)}, indent=1, default=str)[:3500])


if __name__ == "__main__":
    main()
