"""The four primary benchmark methodologies (CSC 1.1.0). Every benchmark uses the SAME measurement path as the signals (execution_s1.measure_raw),
the same R unit rule, the same boundary purging and the same outcome-resolution requirement; a benchmark draw that is not RESOLVED is not drawn.
All randomness is seeded per signal: rng = default_rng([seed, crc32(signal_id)]), so results do not depend on iteration order.

  E_timing          K random same-pair, same-half-year decision days (own day excluded), signed by the signal's direction.          (TC-1,TC-2,MR-1,VB-1,VB-2)
  E_placebo_window  deterministic mean over the admissible same-day placebo windows (non-overlapping, no 16:00-18:00 NY).         (SS-1)
  E_permutation     directions permuted within pair x half-year across the hypothesis' own signal days, K permutations.            (SS-2)
  E_cross_section   same decision date, K draws of one of the other six USD pairs, same USD-relative orientation (clarification C-2). (RS-1)
"""
from __future__ import annotations

import math
import zlib
from dataclasses import dataclass
from datetime import date
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from . import calendar_ny as cal
from .boundaries import SampleWindow
from .daily import VALID_STATUSES, TradingCalendar
from .execution_s1 import RESOLVED, measure_raw
from .pit import MarketData
from .signals import Signal
from .strategies import BASE_CCY, EXIT_CLOCK_NY, true_range

K_TIMING, K_PERM, K_CROSS = 100, 200, 100
MIN_POOL, MIN_PERM_STRATUM, MIN_PLACEBO_FRACTION, MIN_CROSS_PAIRS = 20, 5, 0.5, 3
BENCH_SEED = 20261207


@dataclass(frozen=True)
class Bench:
    e: float
    draw_var: float          # variance of the K draws (for the Monte Carlo error of e); 0 for deterministic benchmarks
    k: int
    n_pool: int
    status: str = "OK"       # OK | POOL_TOO_SMALL | WINDOWS_TOO_FEW | STRATUM_TOO_SMALL | CROSS_TOO_FEW


def _rng(seed: int, signal_id: str) -> np.random.Generator:
    return np.random.default_rng([seed, zlib.crc32(signal_id.encode())])


def half_year(d: date) -> int:
    return d.year * 2 + (1 if d.month > 6 else 0)


@dataclass
class CandidateTable:
    pair: str
    horizon: int
    decision: pd.DatetimeIndex
    label: np.ndarray        # python dates
    half: np.ndarray
    r_long: np.ndarray       # gross R if long at that decision (RESOLVED only)
    unit: np.ndarray         # D at that decision

    def __len__(self) -> int:
        return len(self.r_long)


def build_candidates(md: MarketData, tcal: TradingCalendar, window: SampleWindow, pair: str, horizon: int, holiday_slots) -> CandidateTable:
    f = md.daily_data.frames[pair]
    tr = true_range(f["high"].to_numpy(), f["low"].to_numpy(), f["close"].to_numpy())
    atr = pd.Series(tr).rolling(14).mean().to_numpy()
    dec, lab, half, r, unit = [], [], [], [], []
    for i, (label_ts, row) in enumerate(f.iterrows()):
        L = label_ts.date()
        if row["status"] not in VALID_STATUSES or L.weekday() > 3 or not tcal.is_trading_label(L) or not np.isfinite(atr[i]) or atr[i] <= 0:
            continue
        t0 = row["day_end"]
        exit_t = cal.local_to_utc(tcal.add_trading_days(L, horizon), EXIT_CLOCK_NY, cal.NY)
        if not window.signal_inside(t0, exit_t):
            continue
        o = measure_raw(md, pair, +1, t0 + pd.Timedelta(minutes=60), exit_t, 2.0 * atr[i], holiday_slots)
        if o.category != RESOLVED:
            continue
        dec.append(t0); lab.append(L); half.append(half_year(L)); r.append(o.gross_r); unit.append(2.0 * atr[i])
    return CandidateTable(pair, horizon, pd.DatetimeIndex(dec), np.array(lab, dtype=object), np.array(half, dtype=int), np.array(r, dtype=float), np.array(unit, dtype=float))


def exclusion_calendar_days(direction_lookback_days: int, horizon_days: int) -> int:
    """Calendar days before (and including) the signal day whose candidate forward windows overlap the increments that determined the signal's
    DIRECTION. Without this exclusion the pool contains the very price changes that produced the direction, which biases the paired difference
    (found by simulation: a random walk gave Delta = -0.21 R, p = 0.001, for TC-1; see ALPHA_STATISTICAL_METHOD_VALIDATION.md)."""
    return int(math.ceil((direction_lookback_days + horizon_days) * 7 / 5))


def e_timing(sig: Signal, table: CandidateTable, k: int = K_TIMING, seed: int = BENCH_SEED, exclude_days: int = 0) -> Bench:
    lo = pd.Timestamp(sig.label) - pd.Timedelta(days=exclude_days)
    lab = pd.to_datetime(list(table.label)) if exclude_days else None
    mask = (table.half == half_year(sig.label)) & (table.label != sig.label)
    if exclude_days:
        mask &= ~((lab >= lo) & (lab <= pd.Timestamp(sig.label)))
    pool = table.r_long[mask]
    if len(pool) < MIN_POOL:
        return Bench(float("nan"), float("nan"), k, int(len(pool)), "POOL_TOO_SMALL")
    draws = sig.direction * pool[_rng(seed, sig.signal_id).integers(0, len(pool), size=k)]
    return Bench(float(draws.mean()), float(draws.var(ddof=1)), k, int(len(pool)))


def placebo_start_slots(entry_slot: int, hold_hours: int) -> List[int]:
    """Admissible placebo start slots (0 = 17:00 NY). Window [i, i+h] in hourly slots must: start >= slot 1 (18:00 NY), end <= slot 23 (16:00 NY open),
    and not overlap the test window [entry_slot, entry_slot+h)."""
    return [i for i in range(24) if i >= 1 and i + hold_hours <= 23 and (i + hold_hours <= entry_slot or i >= entry_slot + hold_hours)]


def e_placebo_window(sig: Signal, md: MarketData) -> Bench:
    hold = int(round((sig.exit_target_utc - sig.entry_target_utc) / pd.Timedelta(hours=1)))
    day_start = cal.day_start_utc(sig.label)
    entry_slot = int(round((sig.entry_target_utc - day_start) / pd.Timedelta(hours=1)))
    starts = placebo_start_slots(entry_slot, hold)
    vals = []
    for i in starts:
        t0, t1 = day_start + pd.Timedelta(hours=i), day_start + pd.Timedelta(hours=i + hold)
        f0, p0 = md.h1_open_price_at_exact(sig.pair, t0)
        f1, p1 = md.h1_open_price_at_exact(sig.pair, t1)
        if f0 and f1:
            vals.append(sig.direction * (p1 - p0) / sig.risk_unit)
    if not starts or len(vals) < MIN_PLACEBO_FRACTION * len(starts):
        return Bench(float("nan"), float("nan"), len(starts), len(vals), "WINDOWS_TOO_FEW")
    return Bench(float(np.mean(vals)), 0.0, len(starts), len(vals))


def e_permutation(items: Sequence[tuple], k: int = K_PERM, seed: int = BENCH_SEED) -> Dict[str, Bench]:
    """items: [(Signal, gross_R)] of RESOLVED signals of one hypothesis. Strata = pair x half-year."""
    strata: Dict[tuple, List[tuple]] = {}
    for s, r in items:
        strata.setdefault((s.pair, half_year(s.label)), []).append((s, r))
    out: Dict[str, Bench] = {}
    for key, rows in strata.items():
        n = len(rows)
        if n < MIN_PERM_STRATUM:
            for s, _ in rows:
                out[s.signal_id] = Bench(float("nan"), float("nan"), k, n, "STRATUM_TOO_SMALL")
            continue
        dirs = np.array([s.direction for s, _ in rows], dtype=float)
        rlong = np.array([r / s.direction for s, r in rows], dtype=float)
        rng = np.random.default_rng([seed, zlib.crc32(repr(key).encode())])
        perm_dirs = np.stack([rng.permutation(dirs) for _ in range(k)])           # (k, n)
        mean_dir, var_dir = perm_dirs.mean(axis=0), perm_dirs.var(axis=0, ddof=1)
        for j, (s, _) in enumerate(rows):
            out[s.signal_id] = Bench(float(rlong[j] * mean_dir[j]), float(rlong[j] ** 2 * var_dir[j]), k, n)   # draw variance of rlong*dir
    return out


def e_cross_section(sig: Signal, tables: Dict[str, CandidateTable], reading: str = "usd_relative", k: int = K_CROSS, seed: int = BENCH_SEED) -> Bench:
    own_is_base = sig.pair in BASE_CCY
    ccy_side = int(sig.diagnostics.get("ccy_side", sig.direction if own_is_base else -sig.direction))
    pool = []
    for q, t in tables.items():
        if q == sig.pair:
            continue
        j = np.nonzero(t.label == sig.label)[0]
        if len(j) == 0:
            continue
        dir_q = (ccy_side if q in BASE_CCY else -ccy_side) if reading == "usd_relative" else sig.direction
        pool.append(dir_q * t.r_long[j[0]])
    if len(pool) < MIN_CROSS_PAIRS:
        return Bench(float("nan"), float("nan"), k, len(pool), "CROSS_TOO_FEW")
    pool = np.array(pool)
    draws = pool[_rng(seed, sig.signal_id).integers(0, len(pool), size=k)]
    return Bench(float(draws.mean()), float(draws.var(ddof=1)), k, len(pool))
