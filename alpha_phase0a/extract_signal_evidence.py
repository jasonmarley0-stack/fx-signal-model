"""Project Alpha Phase 0A WP2: bounded, observable historical-evidence
extraction for one recent dashboard signal at a time.

Reuses, never duplicates:
  - independent_reconstruction/historical_sources.py's OandaPracticeSource
    for post-entry S5 bid/ask (already validated across Phase 2/3; same
    24,950s per-request cap, same disk cache, same provenance hashing).
  - src/data/oanda.py's fetch_oanda_candles for pre-entry trend/volatility
    bars (the same helper performance_scorer.py itself already uses in
    production, at a coarser granularity -- a small number of H4 bars over
    a few weeks is well within one OANDA request, no chunking needed).

Per the WP2 brief: begin with one signal, validate, expand sequentially.
Never a single opaque multi-signal command -- each signal gets its own
call to extract_one(), and every request's status/count/range/error is
recorded individually, never silently swallowed into a success/fail
boolean.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "independent_reconstruction"))
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from historical_sources import OandaPracticeSource  # noqa: E402
from data.oanda import fetch_oanda_candles  # noqa: E402

POST_ENTRY_HORIZON_HOURS = 30  # matches performance_scorer.py's own MAX_LOOKAHEAD_HOURS exactly
PRE_ENTRY_LOOKBACK_DAYS = 30   # ample for ATR/trend/momentum per WP3
CACHE_DIR = Path(__file__).resolve().parent / "cache"


def _chunk_fetch_s5(source: OandaPracticeSource, pair: str, start: datetime, end: datetime, log: list) -> list[dict]:
    """Bounded, observable post-entry S5 bid/ask fetch: split [start, end)
    into sub-requests no wider than the source's own per-request cap (with
    the same 10s grid-rounding safety margin fixed in Phase 2B), issuing
    one real/cached request per chunk and recording each attempt's outcome
    individually in `log` -- never one opaque call for the whole span."""
    max_span = OandaPracticeSource.MAX_SPAN_SECONDS - 10
    candles: list[dict] = []
    chunk_start = start
    while chunk_start < end:
        chunk_end = min(chunk_start + timedelta(seconds=max_span), end)
        attempt = {"kind": "s5_bid_ask", "pair": pair, "requested_from_utc": chunk_start.isoformat(),
                   "requested_to_utc": chunk_end.isoformat()}
        try:
            bars = source.fetch(pair, chunk_start, chunk_end)
            attempt["status"] = "ok"
            attempt["candle_count"] = len(bars)
            if bars:
                attempt["actual_from_utc"] = min(b["start_utc"] for b in bars)
                attempt["actual_to_utc"] = max(b["end_utc"] for b in bars)
                attempt["evidence_sha256"] = sorted(set(b["evidence_sha256"] for b in bars))
            candles.extend(bars)
        except Exception as exc:
            attempt["status"] = "error"
            attempt["error"] = str(exc)
        log.append(attempt)
        chunk_start = chunk_end
    return candles


def _fetch_pre_entry_bars(pair: str, entry_time: datetime, log: list) -> list[dict]:
    """One bounded request: H4 mid-price bars covering PRE_ENTRY_LOOKBACK_DAYS
    before entry -- sufficient for ATR/trend/momentum, never S5-resolution
    (that would be hundreds of thousands of bars for no forensic benefit)."""
    start = entry_time - timedelta(days=PRE_ENTRY_LOOKBACK_DAYS)
    attempt = {"kind": "pre_entry_h4", "pair": pair, "requested_from_utc": start.isoformat(),
               "requested_to_utc": entry_time.isoformat()}
    try:
        df = fetch_oanda_candles(pair, granularity="H4", from_time=start, to_time=entry_time, count=None)
        attempt["status"] = "ok"
        attempt["candle_count"] = len(df)
        if len(df):
            attempt["actual_from_utc"] = df.index[0].isoformat()
            attempt["actual_to_utc"] = df.index[-1].isoformat()
        log.append(attempt)
        return [{"time_utc": idx.isoformat(), "open": float(row["open"]), "high": float(row["high"]),
                "low": float(row["low"]), "close": float(row["close"])} for idx, row in df.iterrows()]
    except Exception as exc:
        attempt["status"] = "error"
        attempt["error"] = str(exc)
        log.append(attempt)
        return []


def extract_one(signal: dict, source: OandaPracticeSource) -> dict:
    """signal: one raw record from performance.json (needs pair, direction,
    entry, stop, target, logged_at). Returns a self-contained evidence
    bundle with its own request log -- never shares state across calls."""
    pair = signal["pair"]
    entry_time = datetime.fromisoformat(signal["logged_at"])
    log: list[dict] = []

    pre_entry_bars = _fetch_pre_entry_bars(pair, entry_time, log)

    post_entry_end = min(entry_time + timedelta(hours=POST_ENTRY_HORIZON_HOURS), datetime.now(timezone.utc))
    post_entry_candles = []
    if post_entry_end > entry_time:
        post_entry_candles = _chunk_fetch_s5(source, pair, entry_time, post_entry_end, log)
    else:
        log.append({"kind": "s5_bid_ask", "pair": pair, "status": "skipped",
                    "reason": "post_entry_end <= entry_time (signal too recent for the 30h horizon to have elapsed)"})

    return {
        "signal": signal,
        "post_entry_horizon_hours": POST_ENTRY_HORIZON_HOURS,
        "pre_entry_lookback_days": PRE_ENTRY_LOOKBACK_DAYS,
        "request_log": log,
        "pre_entry_bars_h4": pre_entry_bars,
        "post_entry_candles_s5": post_entry_candles,
    }


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--performance-json", type=Path, required=True)
    p.add_argument("--index", type=int, required=True, help="index into the last-14 signals, 0-based")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()

    d = json.loads(args.performance_json.read_text())
    last14 = d["signals"][-14:]
    signal = last14[args.index]

    import os
    source = OandaPracticeSource(CACHE_DIR, api_key=os.environ.get("OANDA_API_KEY"))
    bundle = extract_one(signal, source)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(bundle, indent=2, default=str))
    ok = sum(1 for a in bundle["request_log"] if a["status"] == "ok")
    err = sum(1 for a in bundle["request_log"] if a["status"] == "error")
    print(f"{signal['pair']} {signal['logged_at']}: {ok} ok, {err} error requests, "
          f"{len(bundle['pre_entry_bars_h4'])} pre-entry H4 bars, "
          f"{len(bundle['post_entry_candles_s5'])} post-entry S5 bars -> {args.out}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
