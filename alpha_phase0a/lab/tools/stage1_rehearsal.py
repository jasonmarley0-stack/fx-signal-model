"""Implementation rehearsal of the Stage 1 pipeline on the REAL CALENDAR STRUCTURE with SYNTHETIC PRICES (no real price enters any computation).

Purpose: catch crashes and coverage surprises (holidays, data-loss days, stray bars, month boundaries, window purge) before the single real run,
without examining any real market result. It reads only the bar-open TIMESTAMPS of the stored in-window H1 series (same loader as the real run,
same window pushdown), discards every price, and substitutes an independent hourly random walk per pair on those exact timestamps.
Prints only structural quantities (counts, coverage, statuses); never a real return.

    .venv/bin/python -m alpha_phase0a.lab.tools.stage1_rehearsal [--B 499]
"""
from __future__ import annotations

import argparse
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "alpha_phase0a")]
from alpha_phase0a.lab import daily, pit, real_data as rd, stage1  # noqa: E402
import spec_registry as sr  # noqa: E402

ORDER = ["TC-1", "TC-2", "MR-1", "VB-1", "VB-2", "RS-1", "SS-1", "SS-2"]


def synthetic_on_real_timestamps(seed: int = 7, vol: float = 0.0012):
    out = {}
    for i, p in enumerate(rd.PAIRS):
        idx = rd.load_pair(p, rd.APPROVED_WINDOW).index            # timestamps only: the price columns are dropped immediately below
        rng = np.random.default_rng([seed, i])
        px = 1.1 * np.exp(np.concatenate([[0.0], np.cumsum(vol * rng.standard_normal(len(idx)))]))
        wig = np.abs(rng.standard_normal((len(idx), 2))) * vol * 0.5 * px[1:, None]
        o, c = px[:-1], px[1:]
        out[p] = pd.DataFrame({"open": o, "high": np.maximum(o, c) + wig[:, 0], "low": np.minimum(o, c) - wig[:, 1], "close": c}, index=idx)
    return out


def main() -> None:
    warnings.filterwarnings("ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=499)
    a = ap.parse_args()
    h1 = synthetic_on_real_timestamps()
    cal = daily.HolidayCalendar.load()
    dd = daily.build_daily(h1, cal)
    md, tcal = pit.MarketData(h1, dd), daily.TradingCalendar(cal)
    cfg = stage1.Stage1Config(n_resamples=a.B, family_size=8, sensitivity=False, spread_primary={p: 1e-4 for p in rd.PAIRS})
    specs = {s["id"]: s for s in sr.load_specs()}
    t0 = time.time()
    res = stage1.run_stage1([specs[i] for i in ORDER], md, tcal, rd.APPROVED_WINDOW, dd.closure_slots, cfg)
    print(f"rehearsal ok in {time.time() - t0:.0f}s (synthetic prices on real timestamps)")
    for r in res:
        c = r.counts
        print(f"{r.spec_id}: fired {c['fired']} accepted {c['accepted']} resolved {c.get('RESOLVED', 0)} missed {c.get('MISSED_ENTRY', 0)} "
              f"unresolved {sum(c.get(k, 0) for k in ('UNRESOLVED_ENTRY_GAP', 'UNRESOLVED_EXIT_GAP', 'UNRESOLVED_EXIT_NO_BAR'))} boundary {c.get('EXCLUDED_BOUNDARY', 0)} "
              f"outcome_cov {r.coverage['outcome_coverage']:.3f} bench_cov {r.coverage['benchmark_coverage']:.3f} status {r.stats_primary.get('status')}")


if __name__ == "__main__":
    main()
