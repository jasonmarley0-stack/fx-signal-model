"""Project Alpha Phase 3 WP15 #12: entry-price substitution sensitivity.

Tests how much the H4-close substitution (used throughout because no
historical tick data exists at 5-year scale) actually differs from a
more realistic simulated fill: a random delay drawn from
[0, 30 minutes] after the bar's close (matching live_scanner.py's own
30-minute polling timer), priced using the M5 pilot data (finer than the
30-day M15/M1 pilot's other granularities, a reasonable proxy for a
live tick within that window).
"""
import csv
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_platform as dp  # noqa: E402

SEED = 20261205
PILOT_START = datetime(2026, 11, 4, tzinfo=timezone.utc)


def main():
    rows = list(csv.DictReader(open(Path(__file__).resolve().parent / "output_wp12" / "reproduced_signals.csv")))
    in_pilot = [r for r in rows if datetime.fromisoformat(r["bar_close_utc"]) >= PILOT_START]
    rng = random.Random(SEED)

    results = []
    for r in in_pilot:
        pair = r["pair"]
        bar_close = datetime.fromisoformat(r["bar_close_utc"])
        delay_minutes = rng.uniform(0, 30)
        sim_poll_time = bar_close + timedelta(minutes=delay_minutes)
        m5 = dp.query_range(pair, "M5", bar_close, sim_poll_time + timedelta(minutes=5))
        if m5.empty:
            continue
        simulated_entry = float(m5.iloc[-1]["close"])
        h4_close_entry = float(r["entry_price_substitute"])
        results.append({"pair": pair, "bar_close_utc": r["bar_close_utc"], "delay_minutes": delay_minutes,
                        "h4_close_entry": h4_close_entry, "simulated_realistic_entry": simulated_entry,
                        "abs_delta": abs(simulated_entry - h4_close_entry)})

    print(f"{len(results)} of {len(in_pilot)} pilot-window signals had usable M5 data", file=sys.stderr)
    if results:
        import statistics
        deltas = [r["abs_delta"] for r in results]
        print(f"mean abs delta: {statistics.fmean(deltas):.6f}, median: {statistics.median(deltas):.6f}, "
              f"max: {max(deltas):.6f}", file=sys.stderr)

    out_path = Path(__file__).resolve().parent.parent / "alpha_phase0a" / "output_wp15" / "entry_sensitivity.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="") as f:
        if results:
            w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
            w.writeheader()
            w.writerows(results)
    print(f"wrote {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
