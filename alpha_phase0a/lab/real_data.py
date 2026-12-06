"""Minimal reviewed real-data loader for the single authorised Stage 1 historical screen (Gate F conditional acceptance, 2026-12-06).

It reads STORED H1 Parquet only (no network, no credentials), and ONLY rows inside the authorised evidence window
[2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC): the window is pushed down as a Parquet row filter, so rows at or after the end (the historical reserve R0,
the excluded period and anything later) are never materialised. A month partition that straddles the end is opened for its in-window rows only.
After loading, the frame is re-checked: no timestamp outside the window, sorted, unique, hour-aligned. A fingerprint (row count, first/last bar,
SHA-256 of the canonical in-window bytes) is returned so the evidence manifest can pin exactly what was read.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, Iterable, Tuple

import pandas as pd
import pyarrow.parquet as pq

from .boundaries import SampleWindow, assert_read_allowed, real_data_guard

PAIRS = ("EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD")
PARQUET_ROOT = Path(__file__).resolve().parents[1] / "data_platform" / "parquet"
APPROVED_WINDOW = SampleWindow(pd.Timestamp("2021-12-05", tz="UTC"), pd.Timestamp("2026-06-05", tz="UTC"))


def _months(start: pd.Timestamp, end_exclusive: pd.Timestamp) -> Iterable[str]:
    last = end_exclusive - pd.Timedelta(nanoseconds=1)
    for p in pd.period_range(start.tz_localize(None).to_period("M"), last.tz_localize(None).to_period("M"), freq="M"):
        yield f"{p.year:04d}-{p.month:02d}"


def fingerprint(df: pd.DataFrame) -> Dict[str, object]:
    h = hashlib.sha256()
    h.update(df.index.asi8.tobytes())
    for c in ("open", "high", "low", "close"):
        h.update(df[c].to_numpy(dtype="float64").tobytes())
    return {"rows": int(len(df)), "first_bar_utc": df.index[0].isoformat(), "last_bar_utc": df.index[-1].isoformat(), "sha256_canonical": h.hexdigest()}


def load_pair(pair: str, window: SampleWindow, root: Path = PARQUET_ROOT) -> pd.DataFrame:
    assert_read_allowed(window, window.start, window.end_exclusive - pd.Timedelta(nanoseconds=1), f"H1 load {pair}")      # refuses any read reaching R0
    frames = []
    for m in _months(window.start, window.end_exclusive):
        path = root / pair / "H1" / f"{m}.parquet"
        if not path.exists():
            continue
        t = pq.read_table(path, columns=["time", "open", "high", "low", "close"],
                          filters=[("time", ">=", window.start.to_pydatetime()), ("time", "<", window.end_exclusive.to_pydatetime())])
        if t.num_rows:
            part = t.to_pandas()
            frames.append(part.set_index("time") if "time" in part.columns else part)
    if not frames:
        raise FileNotFoundError(f"no stored H1 data for {pair} inside the window")
    df = pd.concat(frames).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    if df.index.min() < window.start or df.index.max() >= window.end_exclusive:
        raise AssertionError(f"{pair}: loader returned rows outside the authorised window")
    if (df.index.asi8 % 3_600_000_000_000 != 0).any():
        raise AssertionError(f"{pair}: bar opens are not hour-aligned")
    return df


def load_stage1_market(authorisation: str, window: SampleWindow = APPROVED_WINDOW, pairs: Iterable[str] = PAIRS,
                       root: Path = PARQUET_ROOT) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Dict[str, object]]]:
    """Returns ({pair: H1 frame}, {pair: fingerprint}). Refused unless the authorisation token is the Gate F one AND the window is exactly the approved one."""
    real_data_guard(authorisation, window)
    h1 = {p: load_pair(p, window, root) for p in pairs}
    return h1, {p: fingerprint(df) for p, df in h1.items()}
