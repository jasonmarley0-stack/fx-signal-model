"""Project Alpha Phase 1/2 WP6/WP9: lightweight, reusable historical data
acquisition platform, hardened against ten further independent-review
findings (WP9) before being used for unrestricted (bounded, 5-year)
historical acquisition.

Reuses existing, already-validated provider access (src/data/oanda.py's
fetch_oanda_candles) -- builds a storage, validation and resumability
layer around it, not a new provider client.

Dependency: oandapyV20==0.7.2 (confirmed installed, both the local .venv
and the droplet's venv, via `pip show oandapyV20`) -- see WP9 point 10.
Every test in alpha_phase0a/tests/test_data_platform.py runs with
fetch_oanda_candles monkeypatched; none requires real credentials or
network access, by construction (an explicit, independently reproducible,
credential-free test path).

Credentials: read once from OANDA_API_KEY/OANDA_ACCOUNT_ID environment
variables via the existing src/data/oanda.py helpers; never logged, never
written into the manifest, a conflict log, or any Parquet file.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from dataclasses import dataclass, asdict, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from data.oanda import fetch_oanda_candles  # noqa: E402

DATA_ROOT = Path(__file__).resolve().parent / "data_platform"
PARQUET_ROOT = DATA_ROOT / "parquet"
MANIFEST_PATH = DATA_ROOT / "manifest.json"
CONFLICTS_PATH = DATA_ROOT / "conflicts.json"

CHUNK_DAYS = {"H4": 30, "H1": 15, "M30": 10, "M15": 5, "M5": 2, "M1": 1}
# M30 added for WP10/WP13: Control A's legacy outcome scorer
# (performance_scorer.py's score_trade_outcome()) specifically requires
# M30, which was not otherwise in scope for the 5-year H4/H1 pull or the
# M15/M5/M1 pilot. Acquired narrowly -- per-signal 30h outcome windows,
# never a blanket 5-year M30 pull -- per "additional finer-granularity
# data only where required for the canonical historical controls."
RATE_LIMIT_SLEEP_SECONDS = 0.5
EXPECTED_STEP = {"H4": timedelta(hours=4), "H1": timedelta(hours=1), "M30": timedelta(minutes=30),
                 "M15": timedelta(minutes=15), "M5": timedelta(minutes=5), "M1": timedelta(minutes=1)}
REQUIRED_COLUMNS = {"open", "high", "low", "close"}


def _month_key(d: datetime) -> str:
    return d.strftime("%Y-%m")


def _parquet_path(pair: str, granularity: str, month: str) -> Path:
    p = PARQUET_ROOT / pair / granularity
    p.mkdir(parents=True, exist_ok=True)
    return p / f"{month}.parquet"


def _atomic_write_parquet(df: pd.DataFrame, path: Path) -> None:
    """(WP9 #1): writes to a temp file in the SAME directory, then
    os.replace() -- a crash or kill during the write leaves the original
    file (if any) untouched; the replace itself is a single filesystem
    operation, never a partially-written target file."""
    tmp = path.with_suffix(".parquet.tmp")
    df.to_parquet(tmp)
    tmp.replace(path)  # atomic on POSIX; demonstrated under a real kill in WP9's test/report


def _hash_df(df: pd.DataFrame) -> str:
    return hashlib.sha256(pd.util.hash_pandas_object(df).values.tobytes()).hexdigest()


def _load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text())
    return {"version": 2, "entries": []}


def _save_manifest(manifest: dict) -> None:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=2, default=str))
    tmp.replace(MANIFEST_PATH)


def _load_conflicts() -> list:
    if CONFLICTS_PATH.exists():
        return json.loads(CONFLICTS_PATH.read_text())
    return []


def _save_conflicts(conflicts: list) -> None:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    tmp = CONFLICTS_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(conflicts, indent=2, default=str))
    tmp.replace(CONFLICTS_PATH)


def _chunk_already_acquired(manifest: dict, pair: str, granularity: str, chunk_start: datetime,
                            chunk_end: datetime) -> bool:
    """(Resumability + dedup) -- a chunk marked "ok" is only trusted if its
    partition was independently verified at write time (WP9 #2); an entry
    that failed that verification is recorded as "ok_unverified" and is
    NOT treated as already-acquired, so it will be retried."""
    key = (pair, granularity, chunk_start.isoformat(), chunk_end.isoformat())
    for e in manifest["entries"]:
        if (e["pair"], e["granularity"], e["chunk_start_utc"], e["chunk_end_utc"]) == key and e["status"] == "ok":
            return True
    return False


def validate_raw_candles(df: pd.DataFrame, pair: str, granularity: str, chunk_start: datetime,
                         chunk_end: datetime) -> dict:
    """(WP9 #4 #6): schema, price validity, timestamp alignment/ordering,
    and requested-boundary checks on a freshly-fetched DataFrame, before
    it is trusted as storable. Never silently drops a bad row without
    recording why; never sorts away an ordering problem without flagging
    it first."""
    issues: list[str] = []
    missing_cols = REQUIRED_COLUMNS - set(df.columns)
    if missing_cols:
        return {"valid_df": df.iloc[0:0], "issues": [f"missing required columns: {sorted(missing_cols)}"]}

    if len(df) and not df.index.is_monotonic_increasing:
        issues.append("provider response was not already sorted by timestamp (sorted before storage)")

    clean = df.copy()
    if len(clean):
        price_cols = clean[["open", "high", "low", "close"]]
        bad_price = ~(price_cols.notna().all(axis=1) & (price_cols > 0).all(axis=1) & (clean["high"] >= clean["low"]))
        if bad_price.any():
            issues.append(f"{int(bad_price.sum())} row(s) with invalid price data (NaN, non-positive, or high<low) -- dropped")
            clean = clean[~bad_price]

    if len(clean):
        out_of_range = (clean.index < chunk_start) | (clean.index >= chunk_end)
        if out_of_range.any():
            issues.append(f"{int(out_of_range.sum())} row(s) outside the requested [{chunk_start.isoformat()}, "
                          f"{chunk_end.isoformat()}) boundary -- dropped")
            clean = clean[~out_of_range]

    step = EXPECTED_STEP.get(granularity)
    if step and len(clean):
        # OANDA's own H4/H1 grid is anchored to 22:00 UTC (the FX trading
        # day boundary, aligned to the NY 17:00 EST close), not UTC
        # midnight -- confirmed directly: a real EURUSD H4 pull returned
        # bars at 22:00, 02:00, 06:00... every single one would have been
        # flagged "misaligned" against a midnight-anchored epoch, which
        # would make this check noise rather than signal. Anchoring to the
        # actual observed convention makes a real misalignment (a genuine
        # anomaly) distinguishable from normal OANDA output.
        epoch = datetime(1970, 1, 1, 22, 0, 0, tzinfo=timezone.utc)
        misaligned = [t for t in clean.index if (t.to_pydatetime() - epoch) % step != timedelta(0)]
        if misaligned:
            issues.append(f"{len(misaligned)} row(s) not aligned to the {granularity} grid (anchored to the "
                          "22:00 UTC FX day boundary) -- kept, flagged only")

    return {"valid_df": clean.sort_index(), "issues": issues}


def detect_boundary_gaps(df: pd.DataFrame, granularity: str, chunk_start: datetime, chunk_end: datetime) -> dict:
    """(WP9 #3): leading (requested start to first bar), internal (between
    consecutive bars), and trailing (last bar to requested end) missing
    observations relative to the REQUESTED acquisition range -- not just
    gaps between bars that happen to exist, which would miss a request
    that silently returned nothing for its first or last portion."""
    step = EXPECTED_STEP.get(granularity, timedelta(minutes=5))
    result = {"leading_gap_seconds": None, "trailing_gap_seconds": None, "internal_gaps": []}
    if df.empty:
        result["leading_gap_seconds"] = (chunk_end - chunk_start).total_seconds()
        return result
    first, last = df.index[0].to_pydatetime(), df.index[-1].to_pydatetime()
    if (first - chunk_start) > step * 2:
        result["leading_gap_seconds"] = (first - chunk_start).total_seconds()
    if (chunk_end - last) > step * 2:
        result["trailing_gap_seconds"] = (chunk_end - last).total_seconds()
    for i in range(1, len(df)):
        prev_t, this_t = df.index[i - 1].to_pydatetime(), df.index[i].to_pydatetime()
        if (this_t - prev_t) > step * 3:
            result["internal_gaps"].append({"from_utc": prev_t.isoformat(), "to_utc": this_t.isoformat(),
                                            "seconds": (this_t - prev_t).total_seconds()})
    return result


def _classify_gap_session(from_utc: datetime, to_utc: datetime) -> str:
    """(WP9 #7): reuses measurement.py's session-based (not duration-only)
    weekly-closure check -- the same affirmative-evidence standard applied
    throughout this project, now also applied at the platform/validation
    layer, not just in trade-outcome measurement."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import measurement as meas
    return "weekend_closure" if meas.is_within_known_weekly_closure(from_utc, to_utc) else "unexplained_gap"


@dataclass
class AcquisitionAttempt:
    pair: str
    granularity: str
    chunk_start_utc: str
    chunk_end_utc: str
    status: str  # "ok" | "no_data" | "error" | "skipped_already_acquired" | "ok_unverified"
    row_count: int | None = None
    fetched_content_sha256: str | None = None   # (WP9 #8) hash of the raw provider response
    stored_content_sha256: str | None = None    # (WP9 #8) hash of what's ACTUALLY on disk after merge
    fetched_at_utc: str | None = None
    validation_issues: list = field(default_factory=list)
    boundary_gaps: dict | None = None
    error: str | None = None


def acquire_range(pair: str, granularity: str, start: datetime, end: datetime) -> list[AcquisitionAttempt]:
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
            raw_df = fetch_oanda_candles(pair, granularity=granularity, from_time=chunk_start, to_time=chunk_end, count=None)
            time.sleep(RATE_LIMIT_SLEEP_SECONDS)
            attempt.boundary_gaps = detect_boundary_gaps(raw_df, granularity, chunk_start, chunk_end)
            if raw_df.empty:
                attempt.status = "no_data"
            else:
                validated = validate_raw_candles(raw_df, pair, granularity, chunk_start, chunk_end)
                attempt.validation_issues = validated["issues"]
                clean_df = validated["valid_df"]
                if clean_df.empty:
                    attempt.status = "no_data"
                else:
                    attempt.fetched_content_sha256 = _hash_df(clean_df)
                    stored_hash, conflicts = _append_to_parquet(pair, granularity, clean_df)
                    attempt.stored_content_sha256 = stored_hash
                    if conflicts:
                        attempt.validation_issues.append(f"{len(conflicts)} conflicting duplicate timestamp(s) -- see conflicts.json")
                    verified = _verify_partition(pair, granularity, clean_df)
                    attempt.status = "ok" if verified else "ok_unverified"
                    attempt.row_count = len(clean_df)
                    attempt.fetched_at_utc = datetime.now(timezone.utc).isoformat()
        except Exception as exc:
            attempt.status = "error"
            attempt.error = str(exc)
        attempts.append(attempt)
        manifest["entries"].append(asdict(attempt))
        _save_manifest(manifest)
        chunk_start = chunk_end
    return attempts


def _append_to_parquet(pair: str, granularity: str, df: pd.DataFrame) -> tuple[str, list[dict]]:
    """(WP9 #5 #8): merges new rows into each affected month's Parquet
    file. A duplicate timestamp whose OHLC values are IDENTICAL to what's
    already stored is a true duplicate (dropped silently, as before); one
    whose values DIFFER is a genuine conflict -- never silently
    overwritten. Both the old and new values are preserved in
    conflicts.json (append-only), and the stored copy keeps the
    newly-fetched value with the conflict explicitly logged, not hidden.
    Returns the hash of what ends up ACTUALLY stored (post-merge), for
    (WP9 #8)'s requirement that the fingerprint describe the stored
    dataset, not merely the DataFrame as fetched."""
    conflicts_this_call = []
    last_stored_hash = ""
    for month, group in df.groupby(df.index.strftime("%Y-%m")):
        path = _parquet_path(pair, granularity, month)
        if path.exists():
            existing = pd.read_parquet(path)
            overlap = existing.index.intersection(group.index)
            for t in overlap:
                old_row = existing.loc[t]
                new_row = group.loc[t]
                if not old_row[["open", "high", "low", "close"]].equals(new_row[["open", "high", "low", "close"]]):
                    conflicts_this_call.append({
                        "pair": pair, "granularity": granularity, "timestamp_utc": str(t),
                        "existing": old_row[["open", "high", "low", "close"]].to_dict(),
                        "new": new_row[["open", "high", "low", "close"]].to_dict(),
                        "detected_at_utc": datetime.now(timezone.utc).isoformat(),
                        "resolution": "kept newly-fetched value; original preserved here, not discarded",
                    })
            combined = pd.concat([existing, group])
            combined = combined[~combined.index.duplicated(keep="last")].sort_index()
        else:
            combined = group.sort_index()
        _atomic_write_parquet(combined, path)
        last_stored_hash = _hash_df(combined)

    if conflicts_this_call:
        all_conflicts = _load_conflicts()
        all_conflicts.extend(conflicts_this_call)
        _save_conflicts(all_conflicts)
    return last_stored_hash, conflicts_this_call


def _verify_partition(pair: str, granularity: str, just_written_df: pd.DataFrame) -> bool:
    """(WP9 #2): reads back the relevant month's Parquet file(s) right
    after writing and confirms every timestamp just written is actually
    present with matching values -- a manifest entry is only "ok" (vs.
    "ok_unverified") once this check passes, so a corrupt or truncated
    write is never silently trusted."""
    for month, group in just_written_df.groupby(just_written_df.index.strftime("%Y-%m")):
        path = _parquet_path(pair, granularity, month)
        try:
            on_disk = pd.read_parquet(path)
        except Exception:
            return False
        if not group.index.isin(on_disk.index).all():
            return False
        for t in group.index:
            if not on_disk.loc[t, ["open", "high", "low", "close"]].equals(group.loc[t, ["open", "high", "low", "close"]]):
                return False
    return True


def query_range(pair: str, granularity: str, start: datetime, end: datetime) -> pd.DataFrame:
    months = set()
    cursor = start.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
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
    # Defensive dedup on read, not just on write: if a duplicate timestamp
    # ever ends up on disk (e.g. a future bug, a manually-edited file,
    # cross-month overlap), a caller must never silently receive two rows
    # for the same instant -- caught during this phase's own smoke test.
    df = pd.concat(frames).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    return df[(df.index >= start) & (df.index < end)]


def validate_dataset(pair: str, granularity: str) -> dict:
    """Timestamp monotonicity, duplicate, and session-aware (WP9 #7) gap
    classification across every stored month for this pair/granularity."""
    pair_dir = PARQUET_ROOT / pair / granularity
    if not pair_dir.exists():
        return {"pair": pair, "granularity": granularity, "status": "no_data_stored"}
    frames = [pd.read_parquet(p) for p in sorted(pair_dir.glob("*.parquet"))]
    if not frames:
        return {"pair": pair, "granularity": granularity, "status": "no_data_stored"}
    df = pd.concat(frames).sort_index()
    duplicates = int(df.index.duplicated().sum())
    monotonic = bool(df.index.is_monotonic_increasing)
    step = EXPECTED_STEP.get(granularity)
    gaps = []
    if step and len(df) > 1:
        diffs = df.index.to_series().diff().dropna()
        wide = diffs[diffs > step * 3]
        for t, width in wide.items():
            at = t.to_pydatetime()
            before = at - width
            gaps.append({"before_utc": str(before), "at_utc": str(at), "width_seconds": width.total_seconds(),
                        "classification": _classify_gap_session(before, at)})
    return {"pair": pair, "granularity": granularity, "status": "validated", "row_count": len(df),
            "duplicate_timestamps": duplicates, "monotonic_increasing": monotonic,
            "first_timestamp_utc": str(df.index[0]), "last_timestamp_utc": str(df.index[-1]),
            "gaps_wider_than_3_bars": len(gaps), "gap_detail": gaps[:30]}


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
        counts = {}
        for a in attempts:
            counts[a.status] = counts.get(a.status, 0) + 1
        print(f"{args.pair} {args.granularity}: " + ", ".join(f"{v} {k}" for k, v in counts.items()), file=sys.stderr)
    elif args.cmd == "validate":
        print(json.dumps(validate_dataset(args.pair, args.granularity), indent=2, default=str), file=sys.stderr)


if __name__ == "__main__":
    main()
