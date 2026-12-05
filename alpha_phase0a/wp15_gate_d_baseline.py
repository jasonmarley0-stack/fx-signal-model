"""Project Alpha Phase 3 Gate D: final economic baseline statistics (reconciliation points 1,2,3,5,7).

Reads ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv (final population) and the preserved WP15-checkpoint file
(ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv), and writes alpha_phase0a/output_gate_d/baseline.json.
"""
from __future__ import annotations

import csv
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))
import block_bootstrap as bb  # noqa: E402
import data_platform as dp  # noqa: E402
import drawdown as ddn  # noqa: E402
from spreads import SPREADS  # noqa: E402
from datetime import datetime, timezone  # noqa: E402

OUT = HERE / "output_gate_d"
PERIODS = ("development", "validation")


def load(path):
    return list(csv.DictReader(open(path)))


def f(x):
    return float(x) if x not in (None, "") else None


def pf(rs):
    pos, neg = sum(r for r in rs if r > 0), -sum(r for r in rs if r < 0)
    return pos / neg if neg > 0 else None


def summarize(rows, rfield="r_multiple"):
    rs = [f(r[rfield]) for r in rows if f(r.get(rfield)) is not None]
    if not rs:
        return {"n": 0}
    return {"n": len(rs), "gross_r": sum(rs), "expectancy": st.mean(rs), "median_r": st.median(rs),
            "win_rate": sum(r > 0 for r in rs) / len(rs), "profit_factor": pf(rs), "sd": st.pstdev(rs)}


def cost_bands():
    obs = {r["pair"]: r for r in csv.DictReader(open(REPO / "ALPHA_HISTORICAL_SPREAD_DISTRIBUTIONS.csv"))}
    bands = {"static_snapshot": {p: SPREADS[p] for p in obs}}
    for name, col in (("observed_p50", "median"), ("observed_p75", "p75"), ("observed_p90", "p90"), ("observed_p95", "p95")):
        bands[name] = {p: float(obs[p][col]) for p in obs}
    return bands


def net_rows(rows, spread_by_pair):
    out = []
    for r in rows:
        if f(r.get("r_multiple")) is None:
            continue
        out.append({**r, "net_r": f(r["r_multiple"]) - spread_by_pair[r["pair"]] / f(r["risk"])})
    return out


def main():
    v3 = load(REPO / "ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv")
    v2 = {(r["pair"], r["bar_close_utc"]): r for r in load(REPO / "ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv")}
    ph2 = load(REPO / "ALPHA_CONTROL_B_RESULTS.csv")
    res: dict = {}

    # ---- point 1: population bridge ----
    p2_barrier = [r for r in ph2 if r["first_barrier"] in ("stop", "target")]
    p2_resolved = [r for r in ph2 if r["window_state"] == "resolved"]
    v2_det = [r for r in v2.values() if r["category"] in ("target", "stop")]
    v3_det = [r for r in v3 if r["category"] in ("target", "stop")]
    res["bridge"] = {
        "phase2_first_barrier_in_stop_target": len(p2_barrier),
        "phase2_window_state_resolved": len(p2_resolved),
        "removed_indeterminate_earlier_gap": len(p2_barrier) - len(p2_resolved),
        "wp15_checkpoint_narrative_resolved": len(p2_resolved),
        "wp15_checkpoint_csv_barrier_determined": len(v2_det),
        "removed_purged_boundary_straddle": len(p2_resolved) - len(v2_det),
        "final_v3_barrier_determined": len(v3_det),
        "final_split": dict(Counter(r["category"] for r in v3_det)),
        "phase2_split": dict(Counter(r["first_barrier"] for r in p2_barrier)),
    }
    res["population_v3"] = {p: dict(Counter(r["category"] for r in v3 if r["period"] == p)) for p in PERIODS}
    res["population_v3_all"] = dict(Counter(r["category"] for r in v3))
    res["population_v2_all"] = dict(Counter(r["category"] for r in v2.values()))
    res["v2_to_v3_category_changes"] = {f"{a}->{b}": n for (a, b), n in Counter(
        (v2[(r["pair"], r["bar_close_utc"])]["category"], r["category"]) for r in v3
        if v2[(r["pair"], r["bar_close_utc"])]["category"] != r["category"]).items()}

    # ---- per-period performance, V3 (final) and V2 (checkpoint, stale-close exit) ----
    res["performance"] = {}
    for p in PERIODS:
        rows = [r for r in v3 if r["period"] == p]
        det = [r for r in rows if f(r["r_multiple"]) is not None]
        barrier = [r for r in det if r["category"] in ("target", "stop")]
        te = [r for r in det if r["category"] == "time_exit"]
        res["performance"][p] = {
            "n_period_signals": len(rows), "n_determined": len(det), "coverage": len(det) / len(rows),
            "missed_entry": sum(r["category"] == "missed_entry" for r in rows),
            "indeterminate_evidence_gap": sum(r["category"] == "indeterminate_evidence_gap" for r in rows),
            "realised_all": summarize(det), "barrier_only": summarize(barrier), "time_exit_only": summarize(te),
            "time_exit_kinds": dict(Counter(r["time_exit_kind"] for r in te)),
            "checkpoint_v2_stale_close": summarize([v2[(r["pair"], r["bar_close_utc"])] for r in rows]),
            "hold_hours_latest": {q: float(np.percentile([f(r["hold_hours_latest"]) for r in det], q)) for q in (5, 25, 50, 75, 95)},
            "exit_delay_hours_closure": {q: float(np.percentile([f(r["exit_delay_hours"]) for r in te if r["time_exit_kind"] == "closure_delayed"], q)) for q in (25, 50, 75, 95)},
        }

    # ---- point 7: closure-delayed vs stale-close, same rows ----
    cd = [r for r in v3 if r.get("time_exit_kind") == "closure_delayed"]
    diffs = [f(r["r_multiple"]) - f(v2[(r["pair"], r["bar_close_utc"])]["r_multiple"]) for r in cd]
    res["closure_policy"] = {"n_closure_delayed": len(cd), "mean_r_stale_close": st.mean(f(v2[(r["pair"], r["bar_close_utc"])]["r_multiple"]) for r in cd),
                             "mean_r_closure_delayed": st.mean(f(r["r_multiple"]) for r in cd),
                             "mean_diff": st.mean(diffs), "sd_diff": st.pstdev(diffs), "min_diff": min(diffs), "max_diff": max(diffs),
                             "n_abs_diff_gt_0p5R": sum(abs(d) > 0.5 for d in diffs),
                             "missed_entry_in_closure_rows": sum(r["category"] == "missed_entry" for r in v3),
                             "v2_unresolved_closure_rows": res["population_v2_all"].get("unresolved_closure", 0)}

    # ---- costs ----
    bands = cost_bands()
    res["cost_bands"] = bands
    res["cost_sensitivity"] = {}
    for p in PERIODS:
        rows = [r for r in v3 if r["period"] == p]
        res["cost_sensitivity"][p] = {}
        res["cost_sensitivity"][p]["gross"] = summarize(rows)
        for name, sp in bands.items():
            nr = net_rows(rows, sp)
            res["cost_sensitivity"][p][name] = summarize(nr, "net_r")
        for flat in (0.02, 0.05, 0.10):
            res["cost_sensitivity"][p][f"flat_{flat}R"] = summarize([{**r, "net_r": f(r["r_multiple"]) - flat} for r in rows if f(r["r_multiple"]) is not None], "net_r")

    # ---- points 2 & 3: uncertainty, block sensitivity, ESS ----
    res["uncertainty"] = {}
    for p in PERIODS:
        det = [r for r in v3 if r["period"] == p and f(r["r_multiple"]) is not None]
        res["uncertainty"][p] = {
            "primary_block_days": bb.PRIMARY_BLOCK_DAYS,
            "sensitivity": bb.block_length_sensitivity(det, "r_multiple"),
            "legacy_nonempty_day_cluster_bootstrap": bb.block_bootstrap_mean_ci(det, "r_multiple", n_resamples=5000),
            "acf_daily_mean_r_lags_1_to_10": bb.daily_autocorrelation(det, "r_multiple", 10),
            "n_calendar_days_in_period": None,
        }

    # ---- point 5: drawdown, three ways ----
    closes = {}
    for pair in sorted({r["pair"] for r in v3}):
        h1 = dp.query_range(pair, "H1", datetime(2021, 12, 1, tzinfo=timezone.utc), datetime(2026, 12, 5, tzinfo=timezone.utc))
        s = h1["close"].copy()
        s.index = s.index + pd.Timedelta(hours=1)
        closes[pair] = s
    res["drawdown"] = {}
    for p in PERIODS:
        det = [r for r in v3 if r["period"] == p and f(r["r_multiple"]) is not None]
        res["drawdown"][p] = {
            "signal_ordered": ddn.signal_ordered(det),
            "exit_ordered_latest": ddn.exit_ordered(det),
            "exit_ordered_earliest": ddn.exit_ordered(det, "exit_time_earliest_utc"),
            "concurrent_mtm": ddn.concurrent_mtm(det, closes),
            "checkpoint_v2_signal_ordered": ddn.signal_ordered([v2[(r["pair"], r["bar_close_utc"])] for r in v3 if r["period"] == p]),
        }
    OUT.mkdir(exist_ok=True)
    (OUT / "baseline.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps({k: res[k] for k in ("bridge", "population_v3_all", "v2_to_v3_category_changes", "closure_policy")}, indent=1, default=str))


if __name__ == "__main__":
    main()
