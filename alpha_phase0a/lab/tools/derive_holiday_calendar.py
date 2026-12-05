"""Data-quality tool (NOT a strategy run): derive the versioned holiday-closure calendar from in-sample H1 slot presence.

Reads only bar-open timestamps of the seven stored USD pairs inside the Stage 1-3 sample window (labels 2021-12-06..2026-06-04); no price or
return is used. A label is listed when >= 1 run of >= 6 consecutive hourly slots is absent in ALL seven pairs. Run offline from the repo root:

    .venv/bin/python -m alpha_phase0a.lab.tools.derive_holiday_calendar
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "alpha_phase0a")); sys.path.insert(0, str(ROOT))
from alpha_phase0a.lab import calendar_ny as cal  # noqa: E402
from alpha_phase0a.lab import daily  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]
FIRST, LAST = date(2021, 12, 6), date(2026, 6, 4)
OUT = Path(__file__).resolve().parents[1] / "data" / "holiday_calendar_v1.json"


def main() -> None:
    import data_platform as dp  # lazy: needs oandapyV20 installed; only this derivation tool does
    h1 = {p: dp.query_range(p, "H1", pd.Timestamp("2021-12-05", tz="UTC"), pd.Timestamp("2026-06-05", tz="UTC")) for p in PAIRS}
    h1 = {p: daily.normalise_h1(h) for p, h in h1.items()}
    present = {p: daily._slot_sets(h) for p, h in h1.items()}
    entries, unexplained = [], []
    for l in pd.bdate_range(FIRST, LAST):
        cons = daily.consensus_missing(l, present)
        expl = daily.explained_closure_slots(cons, cal.MIN_CLOSURE_RUN_HOURS)
        per_pair_missing = {p: sorted(set(range(24)) - present[p].get(l, frozenset())) for p in PAIRS}
        if expl:
            entries.append({"label": str(l.date()), "closed_all_day": len(cons) == 24, "consensus_missing_slots": len(cons),
                            "explained_slots": sorted(expl), "pairs_with_extra_unexplained_missing": sorted(p for p, m in per_pair_missing.items() if set(m) - expl)})
        elif any(per_pair_missing.values()):
            unexplained.append({"label": str(l.date()), "consensus_missing_slots": sorted(cons),
                                "per_pair_missing_count": {p: len(m) for p, m in per_pair_missing.items() if m}})
    doc = {"version": "1.0.0", "min_closure_run_hours": cal.MIN_CLOSURE_RUN_HOURS,
           "derived_from": "bar-open timestamps only (no prices/returns) of the seven stored USD H1 series, labels 2021-12-06..2026-06-04 (inside the Stage 1-3 sample window; the historical reserve R0 and the excluded period were not read)",
           "rule": "a label is listed iff at least one run of >= min_closure_run_hours consecutive hourly slots is absent in all seven pairs",
           "scheduling_use": "labels with closed_all_day=true are skipped when counting trading days for scheduled exits",
           "extension_rule": "Labels after 2026-06-04 are NOT listed. A closure on an unlisted label is INVALID_DATA_LOSS (conservative) until management approves a calendar version covering that period.",
           "entries": entries, "unexplained_gap_days_informational": unexplained}
    OUT.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(f"wrote {OUT}: {len(entries)} listed labels, {len(unexplained)} unexplained-gap days")


if __name__ == "__main__":
    main()
