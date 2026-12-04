"""Project Alpha Phase 0B WP3: reproduce the disputed signal_2.json
(USDJPY, target) outcome using production's OWN unmodified
score_trade_outcome() and fetch_oanda_candles() -- not a reimplementation,
the actual functions -- plus genuine M30 and S5 MID candles (never bid/ask
averaged, which Phase 0A's corroboration check used and which WP3
explicitly warns is not provably equal to the true mid extreme).
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "src"))
from performance_scorer import score_trade_outcome, MAX_LOOKAHEAD_HOURS  # noqa: E402 -- production, unmodified
from data.oanda import fetch_oanda_candles  # noqa: E402 -- production, unmodified


def main():
    perf = json.loads((REPO_ROOT / "performance.json").read_text())
    signal = next(s for s in perf["signals"][-14:] if s["logged_at"] == "2026-11-30T10:00:27.526825+00:00")
    print("=== 1. Rerunning production's EXACT score_trade_outcome(), unmodified ===", file=sys.stderr)
    print(json.dumps(signal, indent=2), file=sys.stderr)
    fresh = score_trade_outcome(signal)
    print("fresh score_trade_outcome() result:", json.dumps(fresh, indent=2), file=sys.stderr)

    start = datetime.fromisoformat(signal["logged_at"].replace("Z", "+00:00"))
    end = min(start + timedelta(hours=MAX_LOOKAHEAD_HOURS), datetime.now(timezone.utc))
    print(f"\nMAX_LOOKAHEAD_HOURS={MAX_LOOKAHEAD_HOURS}, start={start}, end={end}", file=sys.stderr)

    print("\n=== 2. Genuine M30 MID candles (production's exact request) ===", file=sys.stderr)
    df_m30 = fetch_oanda_candles(signal["pair"], granularity="M30", from_time=start, to_time=end, count=None)
    print(f"M30 bar count: {len(df_m30)}", file=sys.stderr)
    target = signal["target"]
    direction = 1 if signal["direction"] == "long" else -1
    hits = df_m30[df_m30["high"] >= target] if direction == 1 else df_m30[df_m30["low"] <= target]
    print(f"M30 bars with high >= target ({target}): {len(hits)}", file=sys.stderr)
    if len(hits):
        print(hits.head(3).to_string(), file=sys.stderr)
    print(f"max M30 mid high in window: {df_m30['high'].max() if len(df_m30) else None}", file=sys.stderr)

    print("\n=== 3. Genuine S5 MID candles (never bid/ask averaged), narrow window around the claimed touch ===",
          file=sys.stderr)
    # A full-window S5 request (30h = 21,600 bars) exceeds OANDA's own
    # per-request count limit (confirmed: "Maximum value for 'count'
    # exceeded") -- same reason Phase 0A's S5 fetches were always chunked.
    # This investigation only needs the bar straddling the deadline, so a
    # narrow +/-35min window around it is sufficient and avoids the limit.
    s5_from = end - timedelta(minutes=5)
    s5_to = end + timedelta(minutes=30)
    df_s5 = fetch_oanda_candles(signal["pair"], granularity="S5", from_time=s5_from, to_time=s5_to, count=None)
    print(f"S5 bar count: {len(df_s5)} (window {s5_from} to {s5_to})", file=sys.stderr)
    print(f"max S5 mid high in window: {df_s5['high'].max() if len(df_s5) else None}", file=sys.stderr)
    s5_hits = df_s5[df_s5["high"] >= target]
    print(f"S5 bars with high >= target: {len(s5_hits)}", file=sys.stderr)
    if len(s5_hits):
        print(s5_hits.head(5).to_string(), file=sys.stderr)

    out = {
        "signal": signal, "fresh_score_trade_outcome": fresh,
        "m30_bar_count": len(df_m30), "m30_max_high": float(df_m30["high"].max()) if len(df_m30) else None,
        "m30_bars_touching_target": len(hits),
        "s5_bar_count": len(df_s5), "s5_max_high": float(df_s5["high"].max()) if len(df_s5) else None,
        "s5_bars_touching_target": len(s5_hits),
        "s5_touch_timestamps": [str(t) for t in s5_hits.index[:10]] if len(s5_hits) else [],
    }
    (Path(__file__).resolve().parent / "output_corrected" / "wp3_signal2_investigation.json").write_text(
        json.dumps(out, indent=2, default=str))
    print("\nwrote wp3_signal2_investigation.json", file=sys.stderr)


if __name__ == "__main__":
    main()
