"""Bounded synthetic investigation of the residual MR-1 benchmark bias (management condition at Gate F acceptance). SYNTHETIC DATA ONLY.

Question: in null markets MR-1 shows a small NEGATIVE mean paired difference (-0.017 to -0.03 R at n ~ 78). Which component carries it:
the signals' own gross R, or the E_timing benchmark? Does a variant benchmark pool remove it for a PRINCIPLED reason?

Pre-declared decision rule (written before the runs; see ALPHA_STAGE1_PREREQUISITE_ACCEPTANCE.md):
a pool variant may be adopted only if (a) it follows from the information-window principle already approved in C-6 (candidate days whose forward window
overlaps ANY past information that conditions the signal, direction-determining or gating), (b) it leaves the other seven hypotheses unchanged, and
(c) in every null kind its mean paired difference is within 2.5 standard errors of zero while benchmark coverage stays >= 0.95. A variant is never chosen
for producing favourable performance on any data.

    .venv/bin/python -m alpha_phase0a.lab.investigate_mr1 --reps 300 --procs 6 --out alpha_phase0a/lab/results/mr1_investigation.json
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]
KINDS = {"h1_native": {"native": True}, "h1_native_factor": {"native": True, "common_loading": 0.5},
         "daily_interp": {}, "daily_interp_factor": {"common_loading": 0.5}}
# pool exclusion widths (calendar days before and including the signal day)
VARIANTS = {"frozen_C6": 12, "none_GateE": 0, "regime_window_91": 91, "regime_window_61": 61}


def _one(args):
    warnings.filterwarnings("ignore")
    kind, seed, end = args
    root = Path(__file__).resolve().parents[2]
    sys.path[:0] = [str(root), str(root / "alpha_phase0a")]
    import spec_registry as sr
    from alpha_phase0a.lab import benchmarks as bm, boundaries as bd, daily as dly, pit, scan, stats, synthetic as syn
    labels = syn.trading_labels(date(2022, 1, 3), end)
    kw = dict(KINDS[kind]); native = kw.pop("native", False)
    if "common_loading" in kw:
        kw["common"] = np.random.default_rng(seed + 7).standard_normal(len(labels) * (24 if native else 1))
    h1 = (syn.market_intraday if native else syn.market)(labels, PAIRS, seed=seed, **kw)
    cal = dly.HolidayCalendar.empty(); dd = dly.build_daily(h1, cal); md = pit.MarketData(h1, dd); tcal = dly.TradingCalendar(cal)
    spec = {s["id"]: s for s in sr.load_specs()}["MR-1"]
    win = bd.SampleWindow(pd.Timestamp("2022-01-03", tz="UTC"), pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=6))
    run = scan.run_hypothesis(spec, md, tcal, win, dd.closure_slots)
    res = [s for s in run.accepted if run.outcomes[s.signal_id].category == "RESOLVED"]
    tabs = {}
    out = {"n": len(res), "mean_R": float(np.mean([run.outcomes[s.signal_id].gross_r for s in res])) if res else float("nan"),
           "share_long": float(np.mean([s.direction > 0 for s in res])) if res else float("nan")}
    for name, w in VARIANTS.items():
        d = []
        for s in res:
            if s.pair not in tabs:
                tabs[s.pair] = bm.build_candidates(md, tcal, win, s.pair, 5, dd.closure_slots)
            b = bm.e_timing(s, tabs[s.pair], exclude_days=w)
            if np.isfinite(b.e):
                d.append(run.outcomes[s.signal_id].gross_r - b.e)
        out[name] = {"n": len(d), "mean_delta": float(np.mean(d)) if d else float("nan"), "coverage": len(d) / len(res) if res else float("nan")}
    # sign-randomised control: directions replaced by fair coin flips on the same days and returns -> must be ~0 for every pool
    rng = np.random.default_rng(seed)
    flips = np.where(rng.random(len(res)) < 0.5, 1, -1)
    out["control_random_direction_mean_R"] = float(np.mean([f * run.outcomes[s.signal_id].gross_r * s.direction for f, s in zip(flips, res)])) if res else float("nan")
    return kind, out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=300)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--end", default="2025-12-31")
    ap.add_argument("--out", default="alpha_phase0a/lab/results/mr1_investigation.json")
    a = ap.parse_args()
    jobs = [(k, 500 + i, date.fromisoformat(a.end)) for k in KINDS for i in range(a.reps)]
    t0 = time.time()
    with ProcessPoolExecutor(a.procs) as ex:
        res = list(ex.map(_one, jobs, chunksize=2))
    summ = {}
    for k in KINDS:
        rows = [o for kk, o in res if kk == k]
        s = {"reps": len(rows), "mean_n": float(np.nanmean([r["n"] for r in rows])), "mean_R": [float(np.nanmean([r["mean_R"] for r in rows])), float(np.nanstd([r["mean_R"] for r in rows], ddof=1) / math.sqrt(len(rows)))],
             "share_long": float(np.nanmean([r["share_long"] for r in rows])),
             "control_random_direction_mean_R": float(np.nanmean([r["control_random_direction_mean_R"] for r in rows]))}
        for v in VARIANTS:
            x = np.array([r[v]["mean_delta"] for r in rows], dtype=float)
            s[v] = {"mean_delta": float(np.nanmean(x)), "se": float(np.nanstd(x, ddof=1) / math.sqrt(np.isfinite(x).sum())),
                    "coverage": float(np.nanmean([r[v]["coverage"] for r in rows]))}
        summ[k] = s
    doc = {"reps_per_kind": a.reps, "end": a.end, "variants_calendar_days": VARIANTS, "summary": summ, "runtime_seconds": round(time.time() - t0)}
    p = Path(a.out); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
