"""Data-quality tool (NOT a strategy run): how much of the sample window's signal-eligible days survive the INVALID_DATA_LOSS rule.

Reads stored H1 bar OPEN timestamps and OHLC only to classify days (no signal, return or outcome is computed); window = Stage 1-3 sample [2021-12-05, 2026-06-05).
For each pair: status counts, and the share of trading labels whose trailing k labels contain no INVALID day (k = 15, 21, 22: the shortest to longest
daily-indicator warm-ups used by the eight specifications). Run offline from the repo root:

    .venv/bin/python -m alpha_phase0a.lab.tools.coverage_impact
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "alpha_phase0a")); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "src"))
from alpha_phase0a.lab import daily  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]
OUT = Path(__file__).resolve().parents[1] / "results" / "coverage_impact.json"


def main() -> None:
    import data_platform as dp
    h1 = {p: dp.query_range(p, "H1", pd.Timestamp("2021-12-05", tz="UTC"), pd.Timestamp("2026-06-05", tz="UTC")) for p in PAIRS}
    dd = daily.build_daily(h1, daily.HolidayCalendar.load())
    res = {"window": "[2021-12-05, 2026-06-05)", "status_counts": dd.status_counts, "invalid_labels": {}, "share_with_valid_trailing_window": {}}
    for p in PAIRS:
        fr = dd.frames[p]
        bad = fr["close"].isna() if "close" in fr else fr.iloc[:, 0].isna()
        res["invalid_labels"][p] = [str(i.date()) for i in fr.index[bad]]
        res["share_with_valid_trailing_window"][p] = {str(k): round(float((bad.astype(int).rolling(k).sum().fillna(1) == 0).mean()), 4) for k in (15, 21, 22)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2, sort_keys=True) + "\n")
    print(json.dumps(res["share_with_valid_trailing_window"], indent=1)); print(res["status_counts"]["EURUSD"])


if __name__ == "__main__":
    main()
