"""Project Alpha Phase 1 WP6: lightweight, reusable historical data
acquisition platform. Bounded provider requests, rate-limit-aware,
resumable, persistently cached as partitioned Parquet, content
fingerprinted, timestamp-validated, duplicate-safe, missing-data-
classified, dataset-versioned via a reproducible manifest.

Reuses existing, already-validated provider access (src/data/oanda.py's
fetch_oanda_candles for M1-H4, independent_reconstruction's
OandaPracticeSource pattern for S5 bid/ask) -- builds a storage and
resumability layer around them, not a new provider client.

Credentials: read once from OANDA_API_KEY/OANDA_ACCOUNT_ID environment
variables (via the existing src/data/oanda.py helpers); never logged,
never written into the manifest or any Parquet file.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from data.oanda import fetch_oanda_candles  # noqa: E402

DATA_ROOT = Path(__file__).resolve().parent / "data_platform"
PARQUET_ROOT = DATA_ROOT / "parquet"
MANIFEST_PATH = DATA_ROOT / "manifest.json"

CHUNK_DAYS = {"H4": 30, "H1": 15, "M15": 5, "M5": 2, "M1": 1}  # bounded per-request window by granularity
RATE_LIMIT_SLEEP_SECONDS = 0.5  # rate-limit-aware: a small pause between live provider requests


def _month_key(d: datetime) -> str:
    return d.strftime("%Y-%m")


def _parquet_path(pair: str, granularity: str, month: str) -> Path:
    p = PARQUET_ROOT / pair / granularity
    p.mkdir(parents=True, exist_ok=True)
    return p / f"{month}.parquet"


def _load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text())
    return {"version": 1, "entries": []}


def _save_manifest(manifest: dict) -> None:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=2, default=str))
    tmp.replace(MANIFEST_PATH)  # atomic -- a crash mid-write never corrupts the manifest


def _chunk_already_acquired(manifest: dict, pair: str, granularity: str, chunk_start: datetime,
                            chunk_end: datetime) -> bool:
    """(Resumability + duplicate detection): a chunk is only re-fetched if
    no manifest entry for this exact (pair, granularity, start, end)
    already succeeded -- this is what makes an interrupted acquisition
    resumable from where it left off, and what prevents a second call to
    acquire_range() for an overlapping period from duplicating stored rows."""
    key = (pair, granularity, chunk_start.isoformat(), chunk_end.isoformat())
    for e in manifest["entries"]:
        if (e["pair"], e["granularity"], e["chunk_start_utc"], e["chunk_end_utc"]) == key and e["status"] == "ok":
            return True
    return False


@dataclass
class AcquisitionAttempt:
    pair: str
    granularity: str
    chunk_start_utc: str
    chunk_end_utc: str
    status: str  # "ok" | "no_data" | "error" | "skipped_already_acquired"
    row_count: int | None = None
    content_sha256: str | None = None
    fetched_at_utc: str | None = None
    error: str | None = None


def acquire_range(pair: str, granularity: str, start: datetime, end: datetime) -> list[AcquisitionAttempt]:
    """Bounded, resumable acquisition for [start, end) at `granularity`.
    Splits into CHUNK_DAYS[granularity]-wide requests; each chunk is
    checked against the manifest first (resumability/dedup), then fetched,
    fingerprinted, appended into its month's Parquet file (deduped by
    timestamp on write), and recorded in the manifest -- one entry per
    chunk, saved immediately after that chunk completes, so an interrupted
    run preserves every chunk that finished before the interruption."""
    manifest = _load_manifest()
    chunk_days = CHUNK_DAYS[granularity]
    attempts: list[AcquisitionAttempt] = []

    chunk_start = start
    while chunk_start < end:
        chunk_end = min(chunk_start + timedelta(days=chunk_days), end)
        if _chunk_already_acquired(manifest, pair, granularity, chunk_start, chunk_end):
            attempts.append(AcquisitionAttempt(pair, granularity, chunk_start.isoformat(), chunk_end.isoformat(),
                                               "skipped_already_acquired"))
            chunk_start = chunk_end
            continue
        attempt = AcquisitionAttempt(pair, granularity, chunk_start.isoformat(), chunk_end.isoformat(), "error")
        try:
            df = fetch_oanda_candles(pair, granularity=granularity, from_time=chunk_start, to_time=chunk_end, count=None)
            time.sleep(RATE_LIMIT_SLEEP_SECONDS)
            if df.empty:
                attempt.status = "no_data"  # explicit missing-data classification -- never fabricated, never silently absent
            else:
                content_hash = hashlib.sha256(pd.util.hash_pandas_object(df).values.tobytes()).hexdigest()
                _append_to_parquet(pair, granularity, df)
                attempt.status = "ok"
                attempt.row_count = len(df)
                attempt.content_sha256 = content_hash
                attempt.fetched_at_utc = datetime.now(timezone.utc).isoformat()
        except Exception as exc:
            attempt.status = "error"
            attempt.error = str(exc)
        attempts.append(attempt)
        manifest["entries"].append(asdict(attempt))
        _save_manifest(manifest)  # saved after EVERY chunk -- this is the actual resumability mechanism
        chunk_start = chunk_end
    return attempts


def _append_to_parquet(pair: str, granularity: str, df: pd.DataFrame) -> None:
    """Appends new rows into the relevant month's Parquet file(s),
    deduplicating by timestamp index -- calling acquire_range() twice over
    an overlapping period never produces duplicate stored rows."""
    for month, group in df.groupby(df.index.strftime("%Y-%m")):
        path = _parquet_path(pair, granularity, month)
        if path.exists():
            existing = pd.read_parquet(path)
            combined = pd.concat([existing, group])
            combined = combined[~combined.index.duplicated(keep="last")].sort_index()
        else:
            combined = group.sort_index()
        combined.to_parquet(path)


def query_range(pair: str, granularity: str, start: datetime, end: datetime) -> pd.DataFrame:
    """Reads stored data for [start, end) from whichever monthly Parquet
    files overlap the range -- the one required query capability
    (specified pair, timeframe, date range)."""
    months = set()
    cursor = start.replace(day=1)
    while cursor <= end:
        months.add(_month_key(cursor))
        cursor = (cursor.replace(day=28) + timedelta(days=4)).replace(day=1)
    frames = []
    for month in sorted(months):
        path = _parquet_path(pair, granularity, month)
        if path.exists():
            frames.append(pd.read_parquet(path))
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames).sort_index()
    return df[(df.index >= start) & (df.index < end)]


def validate_dataset(pair: str, granularity: str) -> dict:
    """Timestamp monotonicity, duplicate, and gap validation across every
    stored month for this pair/granularity."""
    pair_dir = PARQUET_ROOT / pair / granularity
    if not pair_dir.exists():
        return {"pair": pair, "granularity": granularity, "status": "no_data_stored"}
    frames = [pd.read_parquet(p) for p in sorted(pair_dir.glob("*.parquet"))]
    if not frames:
        return {"pair": pair, "granularity": granularity, "status": "no_data_stored"}
    df = pd.concat(frames).sort_index()
    duplicates = int(df.index.duplicated().sum())
    monotonic = bool(df.index.is_monotonic_increasing)
    expected_step = {"H4": timedelta(hours=4), "H1": timedelta(hours=1), "M15": timedelta(minutes=15),
                     "M5": timedelta(minutes=5), "M1": timedelta(minutes=1)}.get(granularity)
    gaps = []
    if expected_step and len(df) > 1:
        diffs = df.index.to_series().diff().dropna()
        wide = diffs[diffs > expected_step * 3]  # more than 3 bars' worth missing -- not just a weekend close most of the time
        for t, width in wide.items():
            gaps.append({"before_utc": str(t - width), "at_utc": str(t), "width_seconds": width.total_seconds()})
    return {"pair": pair, "granularity": granularity, "status": "validated", "row_count": len(df),
            "duplicate_timestamps": duplicates, "monotonic_increasing": monotonic,
            "first_timestamp_utc": str(df.index[0]), "last_timestamp_utc": str(df.index[-1]),
            "gaps_wider_than_3_bars": len(gaps), "gap_detail": gaps[:20]}


def main():
    import argparse
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    acq = sub.add_parser("acquire")
    acq.add_argument("--pair", required=True)
    acq.add_argument("--granularity", required=True)
    acq.add_argument("--start", required=True)
    acq.add_argument("--end", required=True)

    val = sub.add_parser("validate")
    val.add_argument("--pair", required=True)
    val.add_argument("--granularity", required=True)

    args = p.parse_args()
    if args.cmd == "acquire":
        start = datetime.fromisoformat(args.start).replace(tzinfo=timezone.utc)
        end = datetime.fromisoformat(args.end).replace(tzinfo=timezone.utc)
        attempts = acquire_range(args.pair, args.granularity, start, end)
        ok = sum(1 for a in attempts if a.status == "ok")
        skipped = sum(1 for a in attempts if a.status == "skipped_already_acquired")
        no_data = sum(1 for a in attempts if a.status == "no_data")
        err = sum(1 for a in attempts if a.status == "error")
        print(f"{args.pair} {args.granularity}: {ok} ok, {skipped} skipped (already acquired), "
              f"{no_data} no_data, {err} error", file=sys.stderr)
    elif args.cmd == "validate":
        print(json.dumps(validate_dataset(args.pair, args.granularity), indent=2, default=str), file=sys.stderr)


if __name__ == "__main__":
    main()
