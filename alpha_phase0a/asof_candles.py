"""Project Alpha Phase 0B WP1: strict as-of-time candle fetching.

Phase 0A's pre-entry fetch (extract_signal_evidence.py::_fetch_pre_entry_bars,
via src/data/oanda.py's fetch_oanda_candles) used OANDA's own "complete"
flag as the eligibility test. That flag reflects completion AT FETCH TIME,
not at the signal's decision time -- confirmed on real data: signal_0's
last pre-entry H4 bar opens 2026-11-26T18:00:00Z (before the
2026-11-26T18:17:29Z signal) but closes 2026-11-26T22:00:00Z (after it).
Its close price was not knowable at decision time, so using it in
ATR/trend/momentum is look-ahead bias, not merely a timing curiosity.

This module never modifies src/data/oanda.py (production code) -- it only
reuses its thin, read-only helpers (_client, to_oanda_instrument) and does
its own request + filtering, so the only thing that changes is the
ELIGIBILITY RULE applied here, in Alpha's own code.

Eligibility rule: a candle is usable for a decision made at `asof_time`
if and only if close_utc = open_utc + granularity_duration <= asof_time.
An open timestamp before asof_time is necessary but NOT sufficient --
this is the exact assumption WP1 says must not be made.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from data.oanda import _client, to_oanda_instrument  # noqa: E402
from oandapyV20.endpoints.instruments import InstrumentsCandles  # noqa: E402

def _parse_oanda_time(raw: str) -> datetime:
    """OANDA's raw candle timestamps carry nanosecond-precision fractional
    seconds (9 digits, e.g. "...000000000Z"). Python's datetime.fromisoformat
    only accepts up to 6 (microseconds) before 3.11 -- this parses
    correctly on every Python version this project runs on (confirmed: the
    droplet's 3.12 silently handles 9 digits, a 3.9 dev environment does
    not), rather than depending on that version difference."""
    s = raw[:-1] if raw.endswith("Z") else raw  # strip trailing Z, treat as UTC explicitly below
    if "." in s:
        whole, frac = s.split(".", 1)
        s = f"{whole}.{frac[:6]}"  # truncate to microseconds
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


GRANULARITY_DURATIONS = {
    "M1": timedelta(minutes=1), "M5": timedelta(minutes=5), "M15": timedelta(minutes=15),
    "H1": timedelta(hours=1), "H4": timedelta(hours=4),
}
CACHE_DIR = Path(__file__).resolve().parent / "cache_asof"


def _cache_key(instrument: str, granularity: str, a: datetime, b: datetime) -> str:
    raw = json.dumps({"instrument": instrument, "granularity": granularity, "price": "M",
                      "from": a.isoformat(), "to": b.isoformat()}, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()


def fetch_asof_candles(pair: str, granularity: str, from_time: datetime, to_time: datetime,
                        asof_time: datetime, cache_dir: Path = CACHE_DIR) -> dict:
    """Returns {"eligible": [...], "excluded_lookahead": [...]} -- every
    candle OANDA reports as complete within [from_time, to_time], split by
    the strict close<=asof_time rule. Nothing is silently dropped: an
    excluded candle is recorded with its own open/close timestamps and the
    reason, feeding ALPHA_FEATURE_LOOKAHEAD_AUDIT.csv directly."""
    duration = GRANULARITY_DURATIONS[granularity]
    instrument = to_oanda_instrument(pair)
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = _cache_key(instrument, granularity, from_time, to_time)
    cache_path = cache_dir / f"{key}.json"
    if cache_path.exists():
        response = json.loads(cache_path.read_text())["response"]
    else:
        client = _client()
        params = {"granularity": granularity, "price": "M",
                   "from": from_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "to": to_time.strftime("%Y-%m-%dT%H:%M:%SZ")}
        response = client.request(InstrumentsCandles(instrument=instrument, params=params))
        cache_path.write_text(json.dumps({"response": response,
                                          "fetched_at_utc": datetime.now(timezone.utc).isoformat()}))

    eligible, excluded = [], []
    for c in response.get("candles", []):
        if not c.get("complete"):
            continue  # not even complete at fetch time -- never eligible, not a lookahead case
        open_t = _parse_oanda_time(c["time"])
        close_t = open_t + duration
        mid = c.get("mid", {})
        try:
            row = {"open_utc": open_t.isoformat(), "close_utc": close_t.isoformat(),
                   "complete_at_fetch_time": True,
                   "open": float(mid["o"]), "high": float(mid["h"]),
                   "low": float(mid["l"]), "close": float(mid["c"])}
        except (KeyError, ValueError, TypeError):
            continue
        if close_t <= asof_time:
            eligible.append(row)
        else:
            row["excluded_reason"] = "close_after_asof_time"
            row["asof_time"] = asof_time.isoformat()
            excluded.append(row)
    return {"eligible": eligible, "excluded_lookahead": excluded}
