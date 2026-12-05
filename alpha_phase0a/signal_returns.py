"""Project Alpha Phase 3 WP16-WP18: ONE return-measurement implementation shared by A3, the benchmarks and every
WP18 variant (reconciliation point 8 -- identical populations, entry/horizon conventions, units, costs, time alignment).

All rules are the frozen ones in ALPHA_PHASE3_FROZEN_COMPARISONS.md / frozen_phase3.py:
  * decision instant = H4 bar open + 4h; entry price = that H4 bar's close (flagged substitution);
  * a signal is eligible only if a real H1 bar opens within 60 s of the decision instant;
  * the horizon price is the close of the last H1 bar whose END <= entry + h, usable only if <= 120 s stale;
  * R unit = max(1.5 * ATR, 10 * static spread), i.e. the stop distance combine_signal() would set.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
import data_platform as dp  # noqa: E402
import frozen_phase3 as FZ  # noqa: E402
import measurement as meas  # noqa: E402
from spreads import SPREADS  # noqa: E402
from strategies.composite import technical_score  # noqa: E402

NS_H = 3_600_000_000_000
PIP = {"EURUSD": 0.0001, "GBPUSD": 0.0001, "USDJPY": 0.01, "USDCHF": 0.0001, "AUDUSD": 0.0001, "USDCAD": 0.0001, "NZDUSD": 0.0001}
PAIRS = tuple(PIP)
DATA_START = datetime(2021, 12, 1, tzinfo=timezone.utc)
DATA_END = datetime(2026, 12, 5, tzinfo=timezone.utc)
WARMUP_BARS = 60


def risk_distance(pair: str, atr: float) -> float:
    return max(1.5 * atr, 10.0 * SPREADS[pair])


def _ns(t) -> int:
    return int(pd.Timestamp(t).tz_convert("UTC").value)


@dataclass
class Market:
    pair: str
    h1_start: np.ndarray
    h1_end: np.ndarray
    h1_open: np.ndarray
    h1_high: np.ndarray
    h1_low: np.ndarray
    h1_close: np.ndarray
    h4: pd.DataFrame            # H4 OHLC joined with the canonical component scores (orb, trend, pattern, atr, tech_score)

    @classmethod
    def load(cls, pair: str) -> "Market":
        h1 = dp.query_range(pair, "H1", DATA_START, DATA_END)
        h4 = dp.query_range(pair, "H4", DATA_START, DATA_END)
        scored = technical_score(h4)
        h4 = h4.join(scored[["orb", "trend", "pattern", "atr", "tech_score"]])
        start = h1.index.values.astype("datetime64[ns]").astype("int64")
        return cls(pair, start, start + NS_H, h1["open"].to_numpy(float), h1["high"].to_numpy(float),
                   h1["low"].to_numpy(float), h1["close"].to_numpy(float), h4)

    # ---- eligibility and prices -------------------------------------------------------------------------------
    def eligible(self, t_ns: np.ndarray) -> np.ndarray:
        i = np.searchsorted(self.h1_start, t_ns, side="left")
        ok = i < len(self.h1_start)
        j = np.minimum(i, len(self.h1_start) - 1)
        return ok & ((self.h1_start[j] - t_ns) <= FZ.MAX_ENTRY_DELAY_SECONDS * 1_000_000_000)

    def horizon_price(self, t_ns: np.ndarray, hours: float) -> np.ndarray:
        """Close of the last H1 bar with END <= t + h, NaN unless its staleness <= freshness tolerance."""
        target = t_ns + int(hours * NS_H)
        j = np.searchsorted(self.h1_end, target, side="right") - 1
        ok = j >= 0
        jj = np.maximum(j, 0)
        stale = (target - self.h1_end[jj]) > FZ.FRESHNESS_TOLERANCE_SECONDS * 1_000_000_000
        out = np.where(ok & ~stale & (self.h1_end[jj] > t_ns), self.h1_close[jj], np.nan)
        return out

    def excursions(self, t_ns: int, direction: str, entry: float, risk: float, window_h: float = FZ.MAX_WINDOW_HOURS) -> dict:
        """Full-window MFE/MAE (independent of stops), only when the window has no UNEXPLAINED gap."""
        i0 = int(np.searchsorted(self.h1_start, t_ns, side="left"))
        i1 = int(np.searchsorted(self.h1_end, t_ns + int(window_h * NS_H), side="right"))
        nan = {"mfe_r": np.nan, "mae_r": np.nan, "time_to_mfe_h": np.nan, "time_to_mae_h": np.nan, "window_has_unexplained_gap": True}
        if i1 - i0 < 1:
            return nan
        s, e = self.h1_start[i0:i1], self.h1_end[i0:i1]
        gaps = []
        if s[0] - t_ns > 60 * 10**9:
            gaps.append((t_ns, s[0]))
        gaps += [(e[k], s[k + 1]) for k in np.nonzero(s[1:] - e[:-1] > 60 * 10**9)[0]]
        if (t_ns + int(window_h * NS_H)) - e[-1] > 60 * 10**9:
            gaps.append((e[-1], t_ns + int(window_h * NS_H)))
        unexplained = any(not meas.is_within_known_weekly_closure(
            datetime.fromtimestamp(a / 1e9, tz=timezone.utc), datetime.fromtimestamp(b / 1e9, tz=timezone.utc)) for a, b in gaps)
        hi, lo = self.h1_high[i0:i1], self.h1_low[i0:i1]
        sign = 1.0 if direction == "long" else -1.0
        fav = (hi - entry) if sign > 0 else (entry - lo)
        adv = (entry - lo) if sign > 0 else (hi - entry)
        kf, ka = int(np.argmax(fav)), int(np.argmax(adv))
        return {"mfe_r": max(0.0, float(fav[kf])) / risk, "mae_r": max(0.0, float(adv[ka])) / risk,
                "time_to_mfe_h": (s[kf] - t_ns) / NS_H, "time_to_mae_h": (s[ka] - t_ns) / NS_H,
                "window_has_unexplained_gap": bool(unexplained)}

    def ma_cross_direction(self, t_ns: np.ndarray) -> np.ndarray:
        """Benchmark D: +1 if MA20 > MA50 of H1 closes with bar END <= t, else -1; 0 if <50 bars of history."""
        csum = np.concatenate([[0.0], np.cumsum(self.h1_close)])
        j = np.searchsorted(self.h1_end, t_ns, side="right")        # number of bars fully closed by t
        out = np.zeros(len(t_ns), dtype=int)
        ok = j >= FZ.BENCHMARK_D_SLOW_BARS
        jj = np.where(ok, j, FZ.BENCHMARK_D_SLOW_BARS)
        fast = (csum[jj] - csum[jj - FZ.BENCHMARK_D_FAST_BARS]) / FZ.BENCHMARK_D_FAST_BARS
        slow = (csum[jj] - csum[jj - FZ.BENCHMARK_D_SLOW_BARS]) / FZ.BENCHMARK_D_SLOW_BARS
        out[ok] = np.where(fast[ok] > slow[ok], 1, -1)
        return out


def signed_returns(market: Market, t_ns: np.ndarray, direction_sign: np.ndarray, entry: np.ndarray, atr: np.ndarray) -> dict:
    """{horizon: {'price_diff': signed price diff, 'pips','atr','r'}} -- NaN where the price is unavailable."""
    risk = np.array([risk_distance(market.pair, a) for a in atr])
    out = {}
    for h in FZ.HORIZONS_HOURS:
        p = market.horizon_price(t_ns, h)
        diff = direction_sign * (p - entry)
        out[h] = {"price_diff": diff, "pips": diff / PIP[market.pair], "atr": diff / atr, "r": diff / risk}
    return {"risk": risk, "by_h": out}


def candidate_bars(market: Market, period_start: datetime, period_end_excl: datetime, warmup: int = WARMUP_BARS) -> pd.DataFrame:
    """All H4 decision instants of a pair usable as a benchmark entry in a period: past warm-up, with a real tradeable
    open at the instant, and with the whole 30 h window inside the period (the same purge rule as A3 trades)."""
    h4 = market.h4.iloc[warmup:].copy()
    h4 = h4[h4["atr"].notna() & (h4["atr"] > 0)]
    h4["t_ns"] = (h4.index.values.astype("datetime64[ns]").astype("int64")) + 4 * NS_H
    inside = (h4["t_ns"] >= _ns(period_start)) & (h4["t_ns"] + FZ.MAX_WINDOW_HOURS * NS_H < _ns(period_end_excl))
    h4 = h4[inside]
    h4 = h4[market.eligible(h4["t_ns"].to_numpy())]
    return h4


# ---------------------------------------------------------------------------------------------------------------
# Populations
# ---------------------------------------------------------------------------------------------------------------
import ast  # noqa: E402
import csv  # noqa: E402
import periods as periods_mod  # noqa: E402

PERIOD_BOUNDS = {"development": (periods_mod.DEVELOPMENT_START, periods_mod.DEVELOPMENT_END),
                 "validation": (periods_mod.DEVELOPMENT_END, periods_mod.VALIDATION_END)}
REPRODUCED = HERE / "output_wp12" / "reproduced_signals.csv"


def load_markets(pairs=PAIRS) -> dict:
    return {p: Market.load(p) for p in pairs}


def population_from_signals(markets: dict, signals: list[dict]) -> pd.DataFrame:
    """Turns fired-signal dicts (pair, bar_close_utc, direction, atr, entry_price_substitute, tech_score) into the
    analysis population: development/validation members only, entry-eligible, with every horizon return attached."""
    rows = []
    for s in signals:
        t = datetime.fromisoformat(s["bar_close_utc"]).astimezone(timezone.utc)
        period = periods_mod.classify_period(t, t + timedelta(hours=FZ.MAX_WINDOW_HOURS))
        rows.append({"pair": s["pair"], "bar_close_utc": t.isoformat(), "t_ns": _ns(t), "period": period,
                     "direction": s["direction"], "sign": 1.0 if s["direction"] == "long" else -1.0,
                     "entry": float(s["entry_price_substitute"]), "atr": float(s["atr"]), "tech_score": float(s["tech_score"])})
    df = pd.DataFrame(rows)
    df["period_all"] = df["period"]
    df = df[df["period"].isin(PERIOD_BOUNDS)].copy()
    df["eligible"] = False
    for pair, g in df.groupby("pair"):
        df.loc[g.index, "eligible"] = markets[pair].eligible(g["t_ns"].to_numpy())
    df["risk"] = [risk_distance(p, a) for p, a in zip(df["pair"], df["atr"])]
    df["risk_pips"] = df["risk"] / df["pair"].map(PIP)
    for h in FZ.HORIZONS_HOURS:
        df[f"p_{h}"] = np.nan
    for pair, g in df.groupby("pair"):
        for h in FZ.HORIZONS_HOURS:
            df.loc[g.index, f"p_{h}"] = markets[pair].horizon_price(g["t_ns"].to_numpy(), h)
    df["ma_dir"] = 0
    for pair, g in df.groupby("pair"):
        df.loc[g.index, "ma_dir"] = markets[pair].ma_cross_direction(g["t_ns"].to_numpy())
    return df.sort_values(["t_ns", "pair"]).reset_index(drop=True)


def a3_signals() -> list[dict]:
    return list(csv.DictReader(open(REPRODUCED)))


def add_signed(df: pd.DataFrame, sign_col: str = "sign", prefix: str = "") -> pd.DataFrame:
    for h in FZ.HORIZONS_HOURS:
        diff = df[sign_col] * (df[f"p_{h}"] - df["entry"])
        df[f"{prefix}diff_{h}"] = diff
        df[f"{prefix}r_{h}"] = diff / df["risk"]
        df[f"{prefix}atr_{h}"] = diff / df["atr"]
        df[f"{prefix}pips_{h}"] = diff / df["pair"].map(PIP)
    return df
