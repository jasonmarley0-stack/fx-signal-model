"""Project Alpha Phase 3 Gate D (reconciliation point 6): demonstrate that `bar_close_utc` is a genuine CLOSING
timestamp (= H4 bar OPEN + 4h), that every measurement entry instant equals it, and that no additional 4h delay is
applied anywhere. Evidence: (1) the 14 known real signals, (2) all 1,897 reproduced signals, (3) H4-vs-H1 closes."""
from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import data_platform as dp  # noqa: E402


def main():
    out = {}
    parity = list(csv.DictReader(open(REPO / "ALPHA_SIGNAL_PARITY_RESULTS.csv")))
    lags_close, lags_open = [], []
    for r in parity:
        logged = datetime.fromisoformat(r["real_logged_at_utc"])
        close = datetime.fromisoformat(r["matched_bar_close_utc"])
        lags_close.append((logged - close).total_seconds())
        lags_open.append((logged - (close - timedelta(hours=4))).total_seconds())
    out["real_signals"] = {
        "n": len(parity), "all_direction_and_score_match": all(r["direction_match"] == "True" and r["score_match"] == "True" for r in parity),
        "logged_minus_bar_close_seconds": {"min": min(lags_close), "median": float(np.median(lags_close)), "max": max(lags_close)},
        "logged_minus_bar_open_seconds_if_bar_close_were_really_the_open": {"min": min(lags_open), "max": max(lags_open)},
        "all_logged_within_30min_after_bar_close": all(0 <= x <= 1800 for x in lags_close),
    }

    sigs = list(csv.DictReader(open(REPO / "alpha_phase0a" / "output_wp12" / "reproduced_signals.csv")))
    widths = {(datetime.fromisoformat(s["bar_close_utc"]) - datetime.fromisoformat(s["bar_open_utc"])) for s in sigs}
    out["all_signals"] = {"n": len(sigs), "distinct_close_minus_open": [str(w) for w in widths]}

    v3 = list(csv.DictReader(open(REPO / "ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv")))
    h1cache, delay0, n_checked, closes_ok, closes_n, maxdiff = {}, 0, 0, 0, 0, 0.0
    for r in v3:
        if r["category"] in ("missed_entry", "excluded_beyond_validation", "purged_boundary_straddle") or not r.get("entry"):
            continue
        n_checked += 1
        t = datetime.fromisoformat(r["bar_close_utc"])
        pair = r["pair"]
        if pair not in h1cache:
            h1cache[pair] = dp.query_range(pair, "H1", datetime(2021, 12, 1, tzinfo=timezone.utc), datetime(2026, 12, 5, tzinfo=timezone.utc))
        h1 = h1cache[pair]
        if t in h1.index:
            delay0 += 1
        last_h1 = t - timedelta(hours=1)
        if last_h1 in h1.index:
            closes_n += 1
            d = abs(float(h1.loc[last_h1, "close"]) - float(r["entry"]))
            maxdiff = max(maxdiff, d / float(r["risk"]))
            closes_ok += d / float(r["risk"]) < 0.01
    out["entry_alignment_all_non_missed_signals"] = {
        "n_checked": n_checked, "first_H1_bar_starts_exactly_at_bar_close": delay0,
        "H4_close_equals_close_of_last_H1_bar_before_bar_close_within_0p01R": closes_ok, "n_with_that_H1_bar": closes_n,
        "max_abs_entry_vs_last_H1_close_in_R": maxdiff}
    (HERE / "output_gate_d" / "entry_convention.json").write_text(json.dumps(out, indent=2, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
