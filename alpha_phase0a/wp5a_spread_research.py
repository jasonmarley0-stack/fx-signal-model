"""Project Alpha Phase 0B WP5A: spread provenance and historical spread
distribution research. Descriptive only -- never changes src/spreads.py,
combiner.py's MIN_RISK_SPREAD_MULTIPLE, or any production file.

Reuses OandaPracticeSource (validated across Phase 2/3/Phase 0A) for
bounded, chunked S5 bid/ask fetches. Pulls a bounded, recent sample per
pair (not multi-year) -- descriptive spread-distribution research, not
the WP7 pilot.

Spread is computed only from temporally-matched bid/ask observations at
the SAME timestamp (same S5 bucket's close), never by subtracting
independently-occurring bid/ask extrema across different instants -- the
exact error the authorization explicitly warned against.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "independent_reconstruction"))
from historical_sources import OandaPracticeSource  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]
SAMPLE_DAYS = 5  # bounded, descriptive sample -- not the WP7 pilot
CACHE_DIR = Path(__file__).resolve().parent / "cache_wp5a"


def fetch_pair_spreads(source: OandaPracticeSource, pair: str, start: datetime, end: datetime,
                       log: list) -> list[dict]:
    """Chunked S5 fetch (same pattern as WP2's extraction), computing
    spread only at timestamps where BOTH sides exist."""
    max_span = OandaPracticeSource.MAX_SPAN_SECONDS - 10
    bid, ask = {}, {}
    chunk_start = start
    while chunk_start < end:
        chunk_end = min(chunk_start + timedelta(seconds=max_span), end)
        attempt = {"pair": pair, "from_utc": chunk_start.isoformat(), "to_utc": chunk_end.isoformat()}
        try:
            bars = source.fetch(pair, chunk_start, chunk_end)
            attempt["status"] = "ok"
            attempt["candle_count"] = len(bars)
            for b in bars:
                (bid if b["side"] == "bid" else ask)[b["start_utc"]] = b
        except Exception as exc:
            attempt["status"] = "error"
            attempt["error"] = str(exc)
        log.append(attempt)
        chunk_start = chunk_end

    common = sorted(set(bid) & set(ask))
    rows = []
    for t in common:
        b, a = bid[t], ask[t]
        bid_close, ask_close = b["close"], a["close"]
        if ask_close < bid_close:
            continue  # inverted/bad tick -- drop, never fabricate
        rows.append({"time_utc": t, "bid": bid_close, "ask": ask_close, "spread": ask_close - bid_close})
    return rows


def main():
    import os
    source = OandaPracticeSource(CACHE_DIR, api_key=os.environ.get("OANDA_API_KEY"))
    end = datetime.now(timezone.utc).replace(microsecond=0)
    start = end - timedelta(days=SAMPLE_DAYS)

    all_log = []
    for pair in PAIRS:
        log = []
        rows = fetch_pair_spreads(source, pair, start, end, log)
        all_log.extend(log)
        out_path = Path(__file__).resolve().parent / "output_wp5a" / f"{pair}_spreads.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps({"pair": pair, "sample_start_utc": start.isoformat(),
                                        "sample_end_utc": end.isoformat(), "rows": rows}, default=str))
        ok = sum(1 for a in log if a["status"] == "ok")
        err = sum(1 for a in log if a["status"] == "error")
        print(f"{pair}: {len(rows)} matched bid/ask observations, {ok} ok / {err} error requests -> {out_path}",
              file=sys.stderr)

    log_path = Path(__file__).resolve().parent / "output_wp5a" / "_request_log.json"
    log_path.write_text(json.dumps(all_log, indent=2, default=str))
    print(f"wrote request log -> {log_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
