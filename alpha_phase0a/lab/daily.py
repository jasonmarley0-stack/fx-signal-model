"""Complete daily-bar construction with expected-session evidence (CSC 1.1.0, amendments 4 and 5).

Every Monday-Friday NY trading-day label is classified per pair:
  COMPLETE            all 24 expected hourly slots present;
  HOLIDAY_SHORTENED   >= 1 slot missing, every missing slot is inside a closure run that (a) lies on a calendar-listed label,
                      (b) is absent in ALL pairs supplied (cross-pair consensus), and (c) is >= MIN_CLOSURE_RUN_HOURS long;
  HOLIDAY_CLOSED      as above with every slot missing (a non-trading day: omitted from the day index);
  INVALID_DATA_LOSS   anything else. A day with unexplained missing slots is never valid merely because it has "enough" bars.
Invalid days stay in the index as NaN rows: a lookback window that contains one yields no signal and nothing is imputed.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Dict, FrozenSet, Iterable, Optional

import numpy as np
import pandas as pd

from . import calendar_ny as cal

COMPLETE, HOLIDAY_SHORTENED, HOLIDAY_CLOSED, INVALID = "COMPLETE", "HOLIDAY_SHORTENED", "HOLIDAY_CLOSED", "INVALID_DATA_LOSS"
VALID_STATUSES = (COMPLETE, HOLIDAY_SHORTENED)
CALENDAR_PATH = Path(__file__).resolve().parent / "data" / "holiday_calendar_v1.json"


@dataclass(frozen=True)
class HolidayCalendar:
    """Versioned list of NY-day labels on which a multi-hour all-pair closure is permitted as evidence."""
    version: str
    listed: FrozenSet[date]
    closed_all_day: FrozenSet[date]
    min_closure_run_hours: int = cal.MIN_CLOSURE_RUN_HOURS

    @staticmethod
    def load(path: Path = CALENDAR_PATH) -> "HolidayCalendar":
        d = json.loads(Path(path).read_text())
        listed = frozenset(date.fromisoformat(e["label"]) for e in d["entries"])
        closed = frozenset(date.fromisoformat(e["label"]) for e in d["entries"] if e["closed_all_day"])
        return HolidayCalendar(d["version"], listed, closed, int(d["min_closure_run_hours"]))

    @staticmethod
    def empty() -> "HolidayCalendar":
        return HolidayCalendar("empty", frozenset(), frozenset())


def normalise_h1(h1: pd.DataFrame) -> pd.DataFrame:
    """Validate the canonical H1 frame: UTC DatetimeIndex (bar open), columns open/high/low/close, unique, sorted, hour-aligned."""
    if not isinstance(h1.index, pd.DatetimeIndex) or h1.index.tz is None:
        raise ValueError("H1 index must be a tz-aware DatetimeIndex (bar-open instants)")
    h1 = h1.tz_convert("UTC") if str(h1.index.tz) != "UTC" else h1
    if not h1.index.is_monotonic_increasing or h1.index.has_duplicates:
        raise ValueError("H1 index must be sorted and unique")
    if ((h1.index.minute != 0) | (h1.index.second != 0)).any():
        raise ValueError("H1 bar opens must be hour-aligned")
    for c in ("open", "high", "low", "close"):
        if c not in h1.columns:
            raise ValueError(f"H1 frame lacks column {c}")
    return h1[["open", "high", "low", "close"]]


def _day_starts(labels: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return (labels - pd.Timedelta(days=1) + pd.Timedelta(hours=17)).tz_localize(cal.NY).tz_convert("UTC")


def _slot_sets(h1: pd.DataFrame) -> Dict[pd.Timestamp, FrozenSet[int]]:
    labels = cal.labels_of_bar_opens(h1.index)
    keep = labels.dayofweek < 5
    sub, lab = h1.index[keep], labels[keep]
    starts = _day_starts(lab)
    slot = np.asarray((sub - starts) / pd.Timedelta(hours=1)).astype(int)
    ok = (slot >= 0) & (slot < 24)
    out: Dict[pd.Timestamp, set] = {}
    for l, s in zip(lab[ok], slot[ok]):
        out.setdefault(l, set()).add(int(s))
    return {k: frozenset(v) for k, v in out.items()}


def consensus_missing(label: pd.Timestamp, present: Dict[str, Dict[pd.Timestamp, FrozenSet[int]]]) -> FrozenSet[int]:
    """Slots absent in EVERY supplied pair (all-pair absence). Empty if there is no cross-pair agreement."""
    full = frozenset(range(24))
    miss = [full - present[p].get(label, frozenset()) for p in present]
    return frozenset.intersection(*miss) if miss else frozenset()


def explained_closure_slots(cons: FrozenSet[int], min_run: int) -> FrozenSet[int]:
    """Consensus-missing slots that belong to a run of >= min_run consecutive slots."""
    if not cons:
        return frozenset()
    s = sorted(cons)
    runs, cur = [], [s[0]]
    for x in s[1:]:
        if x == cur[-1] + 1:
            cur.append(x)
        else:
            runs.append(cur)
            cur = [x]
    runs.append(cur)
    return frozenset(x for r in runs if len(r) >= min_run for x in r)


def classify_pair_day(missing: FrozenSet[int], explained: FrozenSet[int], listed: bool) -> str:
    if not missing:
        return COMPLETE
    if listed and missing <= explained:
        return HOLIDAY_CLOSED if len(missing) == 24 else HOLIDAY_SHORTENED
    return INVALID


@dataclass
class DailyData:
    """Per-pair daily frames plus the closure evidence derived from the same H1 data."""
    frames: Dict[str, pd.DataFrame]
    closure_slots: FrozenSet[pd.Timestamp]       # UTC slot opens that are affirmatively explained holiday closure (all-pair absence)
    calendar: HolidayCalendar
    status_counts: Dict[str, Dict[str, int]] = field(default_factory=dict)


def build_daily(h1_by_pair: Dict[str, pd.DataFrame], calendar: HolidayCalendar, first_label: Optional[date] = None,
                last_label: Optional[date] = None) -> DailyData:
    h1_by_pair = {p: normalise_h1(h) for p, h in h1_by_pair.items()}
    present = {p: _slot_sets(h) for p, h in h1_by_pair.items()}
    all_labels = sorted({l for v in present.values() for l in v})
    if not all_labels:
        raise ValueError("no weekday bars")
    lo = pd.Timestamp(first_label) if first_label else all_labels[0]
    hi = pd.Timestamp(last_label) if last_label else all_labels[-1]
    weekday_labels = pd.bdate_range(lo, hi)
    starts = _day_starts(weekday_labels)

    closure: set = set()
    cons_cache: Dict[pd.Timestamp, FrozenSet[int]] = {}
    for l, st in zip(weekday_labels, starts):
        if l.date() in calendar.listed:
            exp = explained_closure_slots(consensus_missing(l, present), calendar.min_closure_run_hours)
            cons_cache[l] = exp
            closure.update(st + pd.Timedelta(hours=int(k)) for k in exp)

    frames: Dict[str, pd.DataFrame] = {}
    counts: Dict[str, Dict[str, int]] = {}
    full = frozenset(range(24))
    for p, h1 in h1_by_pair.items():
        labels = cal.labels_of_bar_opens(h1.index)
        keep = labels.dayofweek < 5
        g = h1[keep].assign(_label=labels[keep]).groupby("_label")
        agg = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last()})
        rows = []
        cnt = {COMPLETE: 0, HOLIDAY_SHORTENED: 0, HOLIDAY_CLOSED: 0, INVALID: 0}
        for l, st in zip(weekday_labels, starts):
            pres = present[p].get(l, frozenset())
            missing = full - pres
            status = classify_pair_day(missing, cons_cache.get(l, frozenset()), l.date() in calendar.listed)
            cnt[status] += 1
            if status == HOLIDAY_CLOSED:
                continue
            if status == INVALID or l not in agg.index:
                o = hh = ll = c = np.nan
            else:
                o, hh, ll, c = (float(agg.at[l, k]) for k in ("open", "high", "low", "close"))
            rows.append((l, o, hh, ll, c, len(pres), status, st, st + pd.Timedelta(hours=24)))
        df = pd.DataFrame(rows, columns=["label", "open", "high", "low", "close", "n_bars", "status", "day_start", "day_end"]).set_index("label")
        frames[p] = df
        counts[p] = cnt
    return DailyData(frames, frozenset(closure), calendar, counts)


class TradingCalendar:
    """Schedule-only calendar (no market data): Monday-Friday labels minus calendar days that were closed all day."""

    def __init__(self, calendar: HolidayCalendar):
        self._closed = calendar.closed_all_day

    def is_trading_label(self, d: date) -> bool:
        return d.weekday() < 5 and d not in self._closed

    def add_trading_days(self, d: date, n: int) -> date:
        step = 1 if n >= 0 else -1
        k = 0
        cur = d
        while k < abs(n):
            cur = cur + pd.Timedelta(days=step).to_pytimedelta()
            if self.is_trading_label(cur):
                k += 1
        return cur
