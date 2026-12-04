"""Project Alpha Phase 0B WP1 driver: re-fetches pre-entry H4 bars for all
14 recent signals under the strict as-of-time rule (asof_candles.py),
writing one bundle per signal plus a combined lookahead audit. Never
overwrites Phase 0A's original alpha_phase0a/output/signal_*.json files --
writes to a separate output_corrected/ directory, per WP2's instruction to
version rather than overwrite.
"""
import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asof_candles import fetch_asof_candles  # noqa: E402

PRE_ENTRY_LOOKBACK_DAYS = 30
OUT_DIR = Path(__file__).resolve().parent / "output_corrected"
AUDIT_CSV = Path(__file__).resolve().parent.parent / "ALPHA_FEATURE_LOOKAHEAD_AUDIT.csv"


def main():
    perf_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("performance.json")
    d = json.loads(perf_path.read_text())
    last14 = d["signals"][-14:]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    audit_rows = []
    for i, signal in enumerate(last14):
        entry_time = datetime.fromisoformat(signal["logged_at"])
        start = entry_time - timedelta(days=PRE_ENTRY_LOOKBACK_DAYS)
        result = fetch_asof_candles(signal["pair"], "H4", start, entry_time, asof_time=entry_time)

        out_name = f"signal_{i}.json" if i != 0 else "signal_0_usdjpy.json"
        (OUT_DIR / out_name).write_text(json.dumps({
            "signal": signal, "pre_entry_bars_h4_asof": result["eligible"],
            "pre_entry_bars_h4_excluded_lookahead": result["excluded_lookahead"],
        }, indent=2, default=str))

        for row in result["excluded_lookahead"]:
            audit_rows.append({"signal_index": i, "signal_file": out_name, "pair": signal["pair"],
                               "signal_logged_at_utc": signal["logged_at"], **row})
        print(f"{i:2d} {signal['pair']:7s} {signal['logged_at']}: "
              f"{len(result['eligible'])} eligible, {len(result['excluded_lookahead'])} excluded (lookahead)",
              file=sys.stderr)

    with open(AUDIT_CSV, "w", newline="") as f:
        fieldnames = ["signal_index", "signal_file", "pair", "signal_logged_at_utc", "open_utc", "close_utc",
                     "complete_at_fetch_time", "open", "high", "low", "close", "excluded_reason", "asof_time"]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(audit_rows)
    print(f"wrote {len(audit_rows)} excluded-candle audit rows -> {AUDIT_CSV}", file=sys.stderr)


if __name__ == "__main__":
    main()
