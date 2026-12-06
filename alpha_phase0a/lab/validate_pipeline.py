"""End-to-end size and power of the Stage 1 pipeline on synthetic markets (all eight hypotheses). Run from the repo root:

    .venv/bin/python -m alpha_phase0a.lab.validate_pipeline --reps 150 --out alpha_phase0a/lab/results/pipeline_validation.json

NULL markets: independent random walks (optionally with a common factor); the null hypothesis of no timing skill is true by construction, so the
rejection rate of the raw null-centred p at 0.05 estimates the size of the WHOLE chain (signals, lock, measurement, benchmark, paired test).
TREND markets: a slow persistent drift (trend_phi, trend_sd) that momentum-type rules should exploit and reversal-type rules should not: power check."""
from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]
KINDS = {"null_iid": {}, "null_common_factor": {"common_loading": 0.5}, "trend": {"trend_phi": 0.97, "trend_sd": 0.0007},
         "null_h1_native": {"h1_native": True}, "null_h1_native_factor": {"h1_native": True, "common_loading": 0.5}}


def _one(args):
    warnings.filterwarnings("ignore")
    kind, seed, ids, end = args
    sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import spec_registry as sr
    from alpha_phase0a.lab import boundaries as bd, daily as dly, pit, stage1, synthetic as syn
    labels = syn.trading_labels(date(2022, 1, 3), end)
    kw = dict(KINDS[kind])
    native = kw.pop("h1_native", False)
    if "common_loading" in kw:
        kw["common"] = np.random.default_rng(seed + 7).standard_normal(len(labels) * (24 if native else 1))
    h1 = (syn.market_intraday if native else syn.market)(labels, PAIRS, seed=seed, **kw)
    cal = dly.HolidayCalendar.empty()
    dd = dly.build_daily(h1, cal)
    md = pit.MarketData(h1, dd)
    specs = {s["id"]: s for s in sr.load_specs()}
    win = bd.SampleWindow(pd.Timestamp("2022-01-03", tz="UTC"), pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=6))
    out = {}
    for sid in ids:
        r = stage1.evaluate_hypothesis(specs[sid], md, dly.TradingCalendar(cal), win, dd.closure_slots, stage1.Stage1Config(n_resamples=499, sensitivity=False, spread_primary={p: 1e-4 for p in PAIRS}))
        s = r.stats_primary
        out[sid] = (s.get("mean", float("nan")), s.get("p_raw", float("nan")), s.get("n", 0), s.get("ess", float("nan")), r.coverage["benchmark_coverage"])
    return kind, out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=150)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--ids", default="", help="comma-separated hypothesis ids (default: all eight)")
    ap.add_argument("--kinds", default="", help="comma-separated subset of KINDS (default: all)")
    ap.add_argument("--end", default="2024-12-31")
    ap.add_argument("--out", default="alpha_phase0a/lab/results/pipeline_validation.json")
    a = ap.parse_args()
    ids = [i for i in ["TC-1", "TC-2", "MR-1", "VB-1", "VB-2", "RS-1", "SS-1", "SS-2"] if not a.ids or i in a.ids.split(",")]
    kinds = [k for k in KINDS if not a.kinds or k in a.kinds.split(",")]
    jobs = [(k, 100 + i, ids, date.fromisoformat(a.end)) for k in kinds for i in range(a.reps if k != "trend" else max(40, a.reps // 3))]
    t0 = time.time()
    with ProcessPoolExecutor(a.procs) as ex:
        res = list(ex.map(_one, jobs, chunksize=2))
    summary = {}
    for k in kinds:
        rows = [o for kk, o in res if kk == k]
        summary[k] = {}
        for sid in ids:
            v = np.array([o[sid] for o in rows], dtype=float)
            ok = np.isfinite(v[:, 1])
            summary[k][sid] = {"reps": int(len(v)), "valid_p": int(ok.sum()), "mean_delta": float(np.nanmean(v[:, 0])), "sd_delta": float(np.nanstd(v[:, 0])),
                               "rejection_rate_p_lt_0.05": float((v[ok, 1] < 0.05).mean()) if ok.any() else None,
                               "rejection_rate_pos_effect": float(((v[ok, 1] < 0.05) & (v[ok, 0] > 0)).mean()) if ok.any() else None,
                               "mean_n": float(np.nanmean(v[:, 2])), "median_ess": float(np.nanmedian(v[:, 3])), "mean_benchmark_coverage": float(np.nanmean(v[:, 4]))}
    doc = {"end": a.end, "reps_null": a.reps, "B": 499, "summary": summary, "runtime_seconds": round(time.time() - t0)}
    p = Path(a.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    for k in kinds:
        print(k, {s: (round(v["mean_delta"], 3), v["rejection_rate_p_lt_0.05"]) for s, v in summary[k].items()})


if __name__ == "__main__":
    main()
