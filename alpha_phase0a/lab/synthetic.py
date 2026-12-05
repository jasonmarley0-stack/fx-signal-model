"""Synthetic H1 market builders for Stage 0 fixtures. Nothing here reads market data. All series are mid prices on the canonical frame
(UTC bar-open index; open/high/low/close). Two builders:
  * from_daily_ohlc: 24 hourly bars per NY trading day whose daily aggregation reproduces the supplied (O, H, L, C) exactly;
  * from_price_fn:   hourly path from a callable (for hand-computed intraday fixtures).
Weekly closure bars (Fri 17:00 - Sun 17:00 New York) are never generated; arbitrary slots can be dropped to model holidays or data loss."""
from __future__ import annotations

from datetime import date
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set

import numpy as np
import pandas as pd

from . import calendar_ny as cal


def trading_labels(first: date, last: date, closed: Iterable[date] = ()) -> List[date]:
    closed = set(closed)
    return [d.date() for d in pd.bdate_range(first, last) if d.date() not in closed]


def from_daily_ohlc(daily: pd.DataFrame, drop_slots: Optional[Set[pd.Timestamp]] = None, intraday_noise: float = 0.0, noise_seed: int = 0) -> pd.DataFrame:
    """daily: index = NY label (date-like), columns open/high/low/close with low <= min(open,close) <= max(open,close) <= high.
    Bar k (0..23) opens at day_start + k h; opens interpolate linearly from O to C; the first bar's open is O, the last bar's close is C;
    bar 5 carries the day high and bar 17 the day low when the high/low are not already attained. intraday_noise > 0 adds a seeded Brownian
    bridge (endpoints fixed, path clipped to [L, H]) of per-hour scale intraday_noise * (H - L) / sqrt(24)."""
    rows = []
    for lab, r in daily.iterrows():
        lab = pd.Timestamp(lab).normalize()
        o, h, l, c = float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"])
        if not (l <= min(o, c) + 1e-15 and h >= max(o, c) - 1e-15):
            raise ValueError(f"inconsistent OHLC on {lab.date()}")
        start = cal.day_start_utc(lab.date())
        path = np.linspace(o, c, 25)
        if intraday_noise > 0:
            g = np.random.default_rng([noise_seed, int(lab.value // 86_400_000_000_000)])
            w = np.concatenate([[0.0], np.cumsum(g.standard_normal(24))]) * intraday_noise * (h - l) / np.sqrt(24)
            w = w - np.linspace(0, w[-1], 25)
            path = np.clip(path + w, l, h)
            path[0], path[-1] = o, c
        for k in range(24):
            bo, bc = float(path[k]), float(path[k + 1])
            bh, bl = max(bo, bc), min(bo, bc)
            if k == 5:
                bh = h
            if k == 17:
                bl = l
            rows.append((start + pd.Timedelta(hours=k), bo, bh, bl, bc))
    df = pd.DataFrame(rows, columns=["time", "open", "high", "low", "close"]).set_index("time")
    if drop_slots:
        df = df.drop(index=[t for t in drop_slots if t in df.index])
    return df


def from_price_fn(start_utc: pd.Timestamp, end_utc: pd.Timestamp, price_fn: Callable[[pd.Timestamp], float], spread_noise: float = 0.0) -> pd.DataFrame:
    """Hourly bars on [start, end) skipping the weekly closure; open_k = price_fn(t_k), close_k = price_fn(t_k + 1h)."""
    idx = pd.date_range(start_utc, end_utc, freq="1h", inclusive="left", tz="UTC")
    idx = [t for t in idx if not cal.in_weekly_closure(t)]
    rows = []
    for t in idx:
        o, c = float(price_fn(t)), float(price_fn(t + pd.Timedelta(hours=1)))
        rows.append((t, o, max(o, c) + spread_noise, min(o, c) - spread_noise, c))
    return pd.DataFrame(rows, columns=["time", "open", "high", "low", "close"]).set_index("time")


def random_walk_daily(labels: Sequence[date], seed: int, start_price: float = 1.1, daily_vol: float = 0.006, drift: float = 0.0,
                      ar1: float = 0.0, common: Optional[np.ndarray] = None, common_loading: float = 0.0, range_frac: float = 0.6,
                      trend_phi: float = 0.0, trend_sd: float = 0.0) -> pd.DataFrame:
    """Daily OHLC from a (possibly AR(1), possibly factor-driven) log-return series; high/low = wiggle around the open-close range."""
    rng = np.random.default_rng(seed)
    n = len(labels)
    eps = rng.standard_normal(n)
    r = np.zeros(n)
    mu = 0.0
    for i in range(n):
        shock = daily_vol * (np.sqrt(1 - common_loading ** 2) * eps[i] + (common_loading * common[i] if common is not None else 0.0))
        mu = trend_phi * mu + trend_sd * rng.standard_normal()           # slow-moving drift: persistent (trend_phi > 0) or reverting (< 0)
        r[i] = drift + mu + (ar1 * r[i - 1] if i else 0.0) + shock
    c = start_price * np.exp(np.cumsum(r))
    o = np.concatenate([[start_price], c[:-1]])
    wig = np.abs(rng.standard_normal((n, 2))) * daily_vol * range_frac * c[:, None]
    h = np.maximum(o, c) + wig[:, 0]
    l = np.minimum(o, c) - wig[:, 1]
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c}, index=pd.DatetimeIndex(pd.to_datetime(list(labels))))


def market(labels: Sequence[date], pairs: Sequence[str], seed: int = 1, **kw) -> Dict[str, pd.DataFrame]:
    """Independent random-walk H1 series for each pair (shared `common` factor via kw)."""
    noise = kw.pop("intraday_noise", 0.5)
    return {p: from_daily_ohlc(random_walk_daily(labels, seed * 1000 + i, **kw), intraday_noise=noise, noise_seed=seed * 1000 + i) for i, p in enumerate(pairs)}


def intraday_random_walk(labels: Sequence[date], pair_seed: int, start_price: float = 1.1, hourly_vol: float = 0.0012, wiggle: float = 0.5,
                         common: Optional[np.ndarray] = None, common_loading: float = 0.0) -> pd.DataFrame:
    """H1-NATIVE random walk: iid hourly log returns (optionally with a shared hourly factor), continuous across days, high/low = wiggle around
    the bar's open-close range. Unlike `from_daily_ohlc` (whose intraday path interpolates the daily open-close move and therefore has built-in
    within-day continuation), increments in different hours are independent, so intraday rules face a true null. `common` is an array of
    len(labels) * 24 standard normals."""
    rng = np.random.default_rng(pair_seed)
    n = len(labels) * 24
    eps = rng.standard_normal(n)
    r = hourly_vol * (np.sqrt(1 - common_loading ** 2) * eps + (common_loading * common if common is not None else 0.0))
    px = start_price * np.exp(np.concatenate([[0.0], np.cumsum(r)]))
    wig = np.abs(rng.standard_normal((n, 2))) * hourly_vol * wiggle * px[1:, None]
    rows = []
    for i, lab in enumerate(labels):
        start = cal.day_start_utc(pd.Timestamp(lab).date())
        for k in range(24):
            j = i * 24 + k
            o, c = px[j], px[j + 1]
            rows.append((start + pd.Timedelta(hours=k), o, max(o, c) + wig[j, 0], min(o, c) - wig[j, 1], c))
    return pd.DataFrame(rows, columns=["time", "open", "high", "low", "close"]).set_index("time")


def market_intraday(labels: Sequence[date], pairs: Sequence[str], seed: int = 1, **kw) -> Dict[str, pd.DataFrame]:
    return {p: intraday_random_walk(labels, seed * 1000 + i, **kw) for i, p in enumerate(pairs)}
