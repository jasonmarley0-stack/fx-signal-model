"""Pre-execution verification of the historical data and frozen artefacts for the Stage 1 screen (management condition 5/6).

Reads stored H1 bars INSIDE the authorised window only (the loader pushes the window down as a Parquet filter) and verifies:
  integrity     sorted/unique/hour-aligned, no NaN or non-positive prices, OHLC consistency, no bar in a weekly closure, extreme bar moves reported;
  manifest      for every acquisition chunk lying wholly inside the window, the number of stored rows equals the manifest's row_count;
  daily bars    complete-day classification by pair (COMPLETE / HOLIDAY_* / INVALID_DATA_LOSS) with the invalid labels listed;
  boundaries    the last loaded bar precedes 2026-06-05 00:00 UTC; the window object equals the approved window;
  hashes        every specification file against ALPHA_SPECIFICATION_MANIFEST.md, every v1.1.0 'supersedes' hash against the v1.0.0 file bytes.
No strategy is run and no return is computed (extreme bar moves are a data-quality count only).

    .venv/bin/python -m alpha_phase0a.lab.tools.stage1_prerequisites
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "alpha_phase0a")]
from alpha_phase0a.lab import boundaries as bd, calendar_ny as cal, daily, evidence, real_data as rd  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results" / "stage1_prerequisites.json"
MANIFEST_JSON = ROOT / "alpha_phase0a" / "data_platform" / "manifest.json"


def pair_integrity(pair: str, df: pd.DataFrame) -> dict:
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    eps = 1e-9
    closure = [t for t in df.index if cal.in_weekly_closure(t)]
    logret = np.abs(np.log(c / o))
    return {"rows": int(len(df)), "sorted": bool(df.index.is_monotonic_increasing), "unique": bool(df.index.is_unique),
            "hour_aligned": bool((df.index.asi8 % 3_600_000_000_000 == 0).all()), "nan_cells": int(np.isnan(df[["open", "high", "low", "close"]].to_numpy()).sum()),
            "non_positive_prices": int((df[["open", "high", "low", "close"]].to_numpy() <= 0).sum()),
            "high_below_open_or_close": int((h < np.maximum(o, c) - eps).sum()), "low_above_open_or_close": int((l > np.minimum(o, c) + eps).sum()),
            "bars_inside_weekly_closure": len(closure), "max_abs_bar_logreturn": float(logret.max()), "bars_with_abs_logreturn_gt_2pct": int((logret > 0.02).sum()),
            "first_bar_utc": df.index[0].isoformat(), "last_bar_utc": df.index[-1].isoformat(),
            "last_bar_before_window_end": bool(df.index[-1] < bd.APPROVED_END_EXCLUSIVE), "first_bar_in_window": bool(df.index[0] >= bd.APPROVED_START)}


def manifest_rowcounts(pair: str, df: pd.DataFrame) -> dict:
    entries = [e for e in json.loads(MANIFEST_JSON.read_text())["entries"] if e["pair"] == pair and e["granularity"] == "H1" and e["status"] == "ok"]
    mism, checked = [], 0
    for e in entries:
        a, b = pd.Timestamp(e["chunk_start_utc"]), pd.Timestamp(e["chunk_end_utc"])
        if a < bd.APPROVED_START or b > bd.APPROVED_END_EXCLUSIVE:
            continue                                     # chunk reaches outside the window: not compared (its outside rows are not read)
        checked += 1
        n = int(((df.index >= a) & (df.index < b)).sum())
        if n != e["row_count"]:
            mism.append({"chunk_start": e["chunk_start_utc"], "stored_in_window": n, "manifest_row_count": e["row_count"]})
    return {"chunks_inside_window_compared": checked, "mismatches": mism}


def spec_hash_check() -> dict:
    man = (ROOT / "ALPHA_SPECIFICATION_MANIFEST.md").read_text()
    rows = dict(re.findall(r"\| `(alpha_phase0a/phase4_specs/[^`]+)` \| `([0-9a-f]{64})` \|", man))
    bad = [k for k, v in rows.items() if evidence.sha256_file(ROOT / k) != v]
    sup = []
    for p in sorted((ROOT / "alpha_phase0a" / "phase4_specs").glob("*_v1.1.0.json")):
        s = json.loads(p.read_text()).get("supersedes")
        if s and evidence.sha256_file(p.parent / s["file"]) != s["sha256"]:
            sup.append(p.name)
    return {"manifest_rows": len(rows), "hash_mismatches": bad, "supersedes_mismatches": sup}


def main() -> None:
    w = rd.APPROVED_WINDOW
    assert w.start == bd.APPROVED_START and w.end_exclusive == bd.APPROVED_END_EXCLUSIVE
    h1 = {p: rd.load_pair(p, w) for p in rd.PAIRS}
    res = {"window": [str(w.start), str(w.end_exclusive)], "fingerprints": {p: rd.fingerprint(df) for p, df in h1.items()},
           "integrity": {p: pair_integrity(p, df) for p, df in h1.items()}, "manifest_rowcounts": {p: manifest_rowcounts(p, df) for p, df in h1.items()}}
    dd = daily.build_daily({p: daily.normalise_h1(df) for p, df in h1.items()}, daily.HolidayCalendar.load())
    res["daily_status_counts"] = dd.status_counts
    res["invalid_labels"] = {p: [str(i.date()) for i, r in dd.frames[p].iterrows() if r["status"] == daily.INVALID] for p in rd.PAIRS}
    res["daily_label_span"] = {p: [str(dd.frames[p].index[0].date()), str(dd.frames[p].index[-1].date())] for p in rd.PAIRS}
    res["specifications"] = spec_hash_check()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(evidence.canonical_json(res))
    print(json.dumps({"integrity": res["integrity"]["EURUSD"], "manifest": res["manifest_rowcounts"]["EURUSD"], "daily": res["daily_status_counts"]["EURUSD"],
                      "specifications": res["specifications"]}, indent=1)[:2500])


if __name__ == "__main__":
    main()
