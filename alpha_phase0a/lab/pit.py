"""Point-in-time market views. A strategy sees the market only through a PITView(as_of): daily bars whose day has ended by `as_of`
and H1 bars whose open + 1 hour <= as_of. Asking for anything later raises PITViolation (there is no way to read a future value)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from . import daily as dly

HOUR = pd.Timedelta(hours=1)


class PITViolation(RuntimeError):
    pass


@dataclass(frozen=True)
class DailySlice:
    """Daily bars (valid or NaN-invalid) up to the as-of instant; arrays are read-only views."""
    labels: np.ndarray       # numpy datetime64[D]
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    status: Tuple[str, ...]
    day_end: pd.DatetimeIndex

    def __len__(self) -> int:
        return len(self.close)

    def head(self, n: int) -> "DailySlice":
        return DailySlice(self.labels[:n], self.open[:n], self.high[:n], self.low[:n], self.close[:n], self.status[:n], self.day_end[:n])


class MarketData:
    """Immutable bundle of the full (research-window) data. Never handed to strategies directly, only through views."""

    def __init__(self, h1_by_pair: Dict[str, pd.DataFrame], daily_data: dly.DailyData):
        self.pairs = tuple(h1_by_pair)
        self.daily_data = daily_data
        self._h1 = {p: dly.normalise_h1(h) for p, h in h1_by_pair.items()}
        self._h1_ns = {p: h.index.asi8 for p, h in self._h1.items()}
        self._h1_open = {p: h["open"].to_numpy() for p, h in self._h1.items()}
        self._h1_close = {p: h["close"].to_numpy() for p, h in self._h1.items()}
        self._h1_high = {p: h["high"].to_numpy() for p, h in self._h1.items()}
        self._h1_low = {p: h["low"].to_numpy() for p, h in self._h1.items()}
        self._d = {}
        for p, f in daily_data.frames.items():
            self._d[p] = (f.index.values.astype("datetime64[D]"), f["open"].to_numpy(), f["high"].to_numpy(), f["low"].to_numpy(),
                          f["close"].to_numpy(), tuple(f["status"]), pd.DatetimeIndex(f["day_end"]), f["day_end"].values.astype("datetime64[ns]").astype("int64"))

    def view(self, as_of: pd.Timestamp) -> "PITView":
        return PITView(self, as_of)

    # outcome measurement (NOT available to strategies) -----------------------------------------------------------------
    def h1_open_at(self, pair: str, ts: pd.Timestamp, tol_seconds: int) -> Tuple[bool, float, pd.Timestamp]:
        """(found, mid_open, bar_open) for a real bar opening within tol_seconds of ts (|open - ts| <= tol)."""
        ns = self._h1_ns[pair]
        t = pd.Timestamp(ts).value
        j = int(np.searchsorted(ns, t))
        best = None
        for k in (j - 1, j):
            if 0 <= k < len(ns) and abs(int(ns[k]) - t) <= tol_seconds * 1_000_000_000:
                best = k
        if best is None:
            return False, float("nan"), pd.NaT
        return True, float(self._h1_open[pair][best]), pd.Timestamp(int(ns[best]), tz="UTC")

    def first_open_after(self, pair: str, ts: pd.Timestamp, within_hours: int) -> Tuple[bool, float, pd.Timestamp]:
        ns = self._h1_ns[pair]
        t = pd.Timestamp(ts).value
        j = int(np.searchsorted(ns, t, side="right"))
        if j < len(ns) and int(ns[j]) - t <= within_hours * 3_600_000_000_000:
            return True, float(self._h1_open[pair][j]), pd.Timestamp(int(ns[j]), tz="UTC")
        return False, float("nan"), pd.NaT

    def h1_open_price_at_exact(self, pair: str, ts: pd.Timestamp) -> Tuple[bool, float]:
        f, px, _ = self.h1_open_at(pair, ts, 0)
        return f, px


class PITView:
    def __init__(self, md: MarketData, as_of: pd.Timestamp):
        self._md = md
        self.as_of = pd.Timestamp(as_of)
        if self.as_of.tzinfo is None:
            raise ValueError("as_of must be tz-aware")

    @property
    def pairs(self) -> Tuple[str, ...]:
        return self._md.pairs

    def daily(self, pair: str) -> DailySlice:
        lab, o, h, l, c, st, de, de_ns = self._md._d[pair]
        k = int(np.searchsorted(de_ns, self.as_of.value, side="right"))   # days with day_end <= as_of
        return DailySlice(lab[:k], o[:k], h[:k], l[:k], c[:k], st[:k], de[:k])

    def h1_bar(self, pair: str, bar_open: pd.Timestamp) -> Tuple[float, float, float, float]:
        """(open, high, low, close) of the H1 bar opening at bar_open; raises PITViolation unless bar_open + 1h <= as_of."""
        if bar_open + HOUR > self.as_of:
            raise PITViolation(f"bar {bar_open} is not known at {self.as_of}")
        ns = self._md._h1_ns[pair]
        j = int(np.searchsorted(ns, bar_open.value))
        if j >= len(ns) or int(ns[j]) != bar_open.value:
            raise KeyError(f"no bar for {pair} at {bar_open}")
        return (float(self._md._h1_open[pair][j]), float(self._md._h1_high[pair][j]), float(self._md._h1_low[pair][j]), float(self._md._h1_close[pair][j]))

    def has_h1_bar(self, pair: str, bar_open: pd.Timestamp) -> bool:
        if bar_open + HOUR > self.as_of:
            raise PITViolation(f"bar {bar_open} is not known at {self.as_of}")
        ns = self._md._h1_ns[pair]
        j = int(np.searchsorted(ns, bar_open.value))
        return j < len(ns) and int(ns[j]) == bar_open.value
