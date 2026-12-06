"""The eight Phase 4 signal-generation functions (spec v1.1.0). Each is a pure function of (spec, PITView[, calendar]) -> list of Signals.

Purity: no module state, no I/O, no randomness, no access to anything but the PITView. Parameters come from the specification's
`parameters` block, never from literals, so the specification file is the single source of truth.
Rules shared by the daily-state strategies (TC-1, TC-2, MR-1, VB-1, VB-2):
  * state S_d in {-1,0,+1} is a function of the daily bars up to and including day d; None means 'not computable' (warm-up, or any
    day inside the lookback window is INVALID_DATA_LOSS). No imputation.
  * fresh signal: S_d != 0 and S_{d-1} is defined and S_d != S_{d-1} (S_{d-1} is evaluated on the data truncated at d-1).
  * decision only Monday-Thursday at 17:00 New York; ATR14 must be computable (it defines the R unit).
"""
from __future__ import annotations

import math
from datetime import date
from typing import Callable, Dict, List, Optional

import numpy as np
import pandas as pd

from . import calendar_ny as cal
from .daily import TradingCalendar
from .pit import DailySlice, PITView
from .signals import Signal, dst_mismatch

SIGMA_FLOOR = 1e-12
EXIT_CLOCK_NY = "18:00"
BASE_CCY = {"EURUSD": "EUR", "GBPUSD": "GBP", "AUDUSD": "AUD", "NZDUSD": "NZD"}
QUOTE_CCY = {"USDJPY": "JPY", "USDCHF": "CHF", "USDCAD": "CAD"}
CURRENCIES = ("AUD", "CAD", "CHF", "EUR", "GBP", "JPY", "NZD", "USD")


# ---- indicators (last-value functions on trailing arrays; NaN anywhere in a window -> None) -------------------------------------
def true_range(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> np.ndarray:
    tr = np.full(len(c), np.nan)
    if len(c) > 1:
        tr[1:] = np.maximum.reduce([h[1:] - l[1:], np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])])
    return tr


def mean_last(x: np.ndarray, n: int) -> Optional[float]:
    if len(x) < n:
        return None
    w = x[-n:]
    return float(w.mean()) if np.isfinite(w).all() else None


def atr_last(d: DailySlice, n: int = 14) -> Optional[float]:
    return mean_last(true_range(d.high, d.low, d.close), n)


def sigma_last(c: np.ndarray, n: int) -> Optional[float]:
    """Sample std (ddof=1) of the last n daily log returns; needs n+1 finite closes."""
    if len(c) < n + 1:
        return None
    w = c[-(n + 1):]
    if not np.isfinite(w).all() or (w <= 0).any():
        return None
    s = float(np.std(np.diff(np.log(w)), ddof=1))
    return s if s > SIGMA_FLOOR else None          # floating-point 'zero' (constant returns give ~1e-18, not exactly 0)


def _z(c: np.ndarray, lookback: int, sigma_n: int) -> Optional[float]:
    """z = ln(C_d / C_{d-lookback}) / (sigma_n * sqrt(lookback)); every close in the needed window must be finite."""
    s = sigma_last(c, sigma_n)
    if s is None or len(c) < lookback + 1 or not np.isfinite(c[-(lookback + 1):]).all() or (c[-(lookback + 1):] <= 0).any():
        return None
    return math.log(c[-1] / c[-1 - lookback]) / (s * math.sqrt(lookback))


# ---- state functions (arrays end at day d) ---------------------------------------------------------------------------------
def state_tc1(d: DailySlice, p: dict) -> Optional[int]:
    z = _z(d.close, p["lookback_days"], p["sigma_window_days"])
    if z is None:
        return None
    return 1 if z >= p["z_threshold"] else (-1 if z <= -p["z_threshold"] else 0)


def state_tc2(d: DailySlice, p: dict) -> Optional[int]:
    z60 = _z(d.close, p["trend_lookback_days"], p["sigma_window_days"])
    atr = atr_last(d, 14)
    w = p["pullback_window_days"]
    if z60 is None or atr is None or atr <= 0 or len(d) < w or not np.isfinite(d.close[-w:]).all():
        return None
    p_up = (d.close[-w:].max() - d.close[-1]) / atr
    p_dn = (d.close[-1] - d.close[-w:].min()) / atr
    if z60 >= p["trend_z_threshold"] and p_up >= p["pullback_depth_atr"]:
        return 1
    if z60 <= -p["trend_z_threshold"] and p_dn >= p["pullback_depth_atr"]:
        return -1
    return 0


def state_mr1(d: DailySlice, p: dict) -> Optional[int]:
    z3 = _z(d.close, p["move_lookback_days"], p["sigma_window_days"])
    z60 = _z(d.close, p["regime_lookback_days"], p["sigma_window_days"])
    if z3 is None or z60 is None:
        return None
    if abs(z3) >= p["move_z_threshold"] and abs(z60) < p["regime_z_max"]:
        return -int(np.sign(z3))
    return 0


def _rho_series(d: DailySlice, short: int, long_: int, tail: int) -> np.ndarray:
    tr = pd.Series(true_range(d.high[-tail:], d.low[-tail:], d.close[-tail:]))
    return (tr.rolling(short).mean() / tr.rolling(long_).mean()).to_numpy()


def state_vb1(d: DailySlice, p: dict) -> Optional[int]:
    W, mem = p["percentile_window_days"], p["compression_memory_days"]
    need = p["atr_long_days"] + W + mem + 2
    if len(d) < need:
        return None
    rho = _rho_series(d, p["atr_short_days"], p["atr_long_days"], need + 5)
    n = len(rho)
    max_count = int(round(p["compression_percentile"] * W))
    ks = []
    for j in range(1, mem + 1):
        i = n - 1 - j
        base = rho[i - W:i]
        if i - W < 0 or not np.isfinite(rho[i]) or not np.isfinite(base).all():
            return None
        ks.append(1 if int((base < rho[i]).sum()) <= max_count else 0)
    ch = p["channel_days"]
    hi, lo = d.high[-(ch + 1):-1], d.low[-(ch + 1):-1]
    if len(hi) < ch or not (np.isfinite(hi).all() and np.isfinite(lo).all() and np.isfinite(d.close[-1])):
        return None
    if max(ks) == 0:
        return 0
    return 1 if d.close[-1] > hi.max() else (-1 if d.close[-1] < lo.min() else 0)


def state_vb2(d: DailySlice, p: dict) -> Optional[int]:
    tr = true_range(d.high, d.low, d.close)
    base = mean_last(tr[:-1], p["atr_baseline_days"])
    if base is None or not np.isfinite(tr[-1]) or not np.isfinite(d.close[-1]):
        return None
    if tr[-1] < p["expansion_multiple"] * base or d.high[-1] <= d.low[-1]:
        return 0
    clv = (d.close[-1] - d.low[-1]) / (d.high[-1] - d.low[-1])
    return 1 if clv >= p["clv_extreme"] else (-1 if clv <= 1 - p["clv_extreme"] else 0)


STATE_FNS: Dict[str, Callable[[DailySlice, dict], Optional[int]]] = {"TC-1": state_tc1, "TC-2": state_tc2, "MR-1": state_mr1, "VB-1": state_vb1, "VB-2": state_vb2}


# ---- signal construction ---------------------------------------------------------------------------------------------------
def _daily_exit(label: date, n_days: int, tcal: TradingCalendar) -> pd.Timestamp:
    return cal.local_to_utc(tcal.add_trading_days(label, n_days), EXIT_CLOCK_NY, cal.NY)


def generate_daily_state(spec: dict, view: PITView, tcal: TradingCalendar, pair: str) -> List[Signal]:
    sid, p = spec["id"], spec["parameters"]
    d = view.daily(pair)
    if len(d) < 2 or d.day_end[-1] != view.as_of:
        return []                                           # not a decision instant for this pair
    label = pd.Timestamp(d.labels[-1]).date()
    if label.weekday() > 3 or not tcal.is_trading_label(label):
        return []                                           # decisions Monday-Thursday only
    fn = STATE_FNS[sid]
    s_now, s_prev = fn(d, p), fn(d.head(len(d) - 1), p)
    atr = atr_last(d, 14)
    if s_now in (None, 0) or s_prev is None or s_now == s_prev or atr is None or atr <= 0:
        return []
    n = p["horizon_days"]
    return [Signal(sid, pair, int(s_now), label, view.as_of, view.as_of + pd.Timedelta(minutes=60), _daily_exit(label, n, tcal), atr, n,
                   dst_mismatch(view.as_of), {"state_prev": float(s_prev)})]


def generate_rs1(spec: dict, view: PITView, tcal: TradingCalendar) -> List[Signal]:
    p = spec["parameters"]
    lb = p["lookback_days"]
    slices = {pr: view.daily(pr) for pr in view.pairs}
    if any(len(s) < lb + 1 or s.day_end[-1] != view.as_of for s in slices.values()):
        return []
    labels = {pd.Timestamp(s.labels[-1]) for s in slices.values()}
    first = {pd.Timestamp(s.labels[-1 - lb]) for s in slices.values()}
    if len(labels) != 1 or len(first) != 1:
        return []                                           # cross-pair day misalignment: no signal
    label = labels.pop().date()
    if label.weekday() != 0 or not tcal.is_trading_label(label):
        return []                                           # Monday decisions only
    q = {"USD": 0.0}
    for pr, s in slices.items():
        w = s.close[-(lb + 1):]
        if len(w) < lb + 1 or not np.isfinite(w).all() or (w <= 0).any() or any(x != "COMPLETE" and x != "HOLIDAY_SHORTENED" for x in s.status[-(lb + 1):]):
            return []                                       # any invalid day in any pair's window: no signal this week
        ret = math.log(w[-1] / w[0])
        q[BASE_CCY[pr] if pr in BASE_CCY else QUOTE_CCY[pr]] = ret if pr in BASE_CCY else -ret
    if set(q) != set(CURRENCIES):
        return []
    qbar = sum(q.values()) / 8.0
    strength = {c: q[c] - qbar for c in CURRENCIES}
    c_max = sorted(CURRENCIES, key=lambda c: (-strength[c], c))[0]
    c_min = sorted(CURRENCIES, key=lambda c: (strength[c], c))[0]
    out: List[Signal] = []
    for ccy, side in ((c_max, +1), (c_min, -1)):
        if ccy == "USD":
            continue
        pr = next(k for k, v in {**BASE_CCY, **QUOTE_CCY}.items() if v == ccy)
        direction = side if pr in BASE_CCY else -side          # buy non-USD ccy = long base pair / short USDxxx
        atr = atr_last(slices[pr], 14)
        if atr is None or atr <= 0:
            continue
        n = p["horizon_days"]
        out.append(Signal("RS-1", pr, direction, label, view.as_of, view.as_of + pd.Timedelta(minutes=60), _daily_exit(label, n, tcal), atr, n,
                          dst_mismatch(view.as_of), {"strength": strength[ccy], "ccy_side": float(side)}))
    return out


def _london_instant(label: date, hhmm: str) -> pd.Timestamp:
    return cal.local_to_utc(label, hhmm, cal.LON)


def _last_closed_atr(view: PITView, pair: str) -> Optional[float]:
    d = view.daily(pair)
    return atr_last(d, 14) if len(d) else None


def generate_ss1(spec: dict, view: PITView, tcal: TradingCalendar) -> List[Signal]:
    p = spec["parameters"]
    ny_label = (view.as_of.tz_convert(cal.NY) + pd.Timedelta(hours=7)).date()
    if ny_label.weekday() > 4 or not tcal.is_trading_label(ny_label) or view.as_of != _london_instant(view.as_of.tz_convert(cal.LON).date(), p["window_start_london"]):
        return []
    exit_t = _london_instant(view.as_of.tz_convert(cal.LON).date(), p["window_end_london"])
    out = []
    for pr in p["pairs"]:
        atr = _last_closed_atr(view, pr)
        if atr is None or atr <= 0:
            continue
        direction = 1 if p["directions"][pr] == "long" else -1
        out.append(Signal("SS-1", pr, direction, ny_label, view.as_of, view.as_of, exit_t, atr, None, dst_mismatch(view.as_of)))
    return out


def generate_ss2(spec: dict, view: PITView, tcal: TradingCalendar, pair: str) -> List[Signal]:
    p = spec["parameters"]
    lon_date = view.as_of.tz_convert(cal.LON).date()
    ny_label = (view.as_of.tz_convert(cal.NY) + pd.Timedelta(hours=7)).date()
    if ny_label.weekday() > 4 or not tcal.is_trading_label(ny_label) or view.as_of != _london_instant(lon_date, p["formation_end_london"]):
        return []
    start = _london_instant(lon_date, p["formation_start_london"])
    n_bars = int(round((view.as_of - start) / pd.Timedelta(hours=1)))
    try:
        bars = [view.h1_bar(pair, start + pd.Timedelta(hours=k)) for k in range(n_bars)]
    except KeyError:
        return []                                           # a missing formation bar: no signal, nothing imputed
    m = bars[-1][3] - bars[0][0]                            # P_end (close of last formation bar) - P_start (open of first)
    atr = _last_closed_atr(view, pair)
    if atr is None or atr <= 0 or abs(m) < p["threshold_atr"] * atr:
        return []
    entry = _london_instant(lon_date, p["entry_london"])
    exit_t = entry + pd.Timedelta(hours=p["hold_hours"])
    return [Signal("SS-2", pair, 1 if m > 0 else -1, ny_label, view.as_of, entry, exit_t, atr, None, dst_mismatch(view.as_of), {"m_over_atr": m / atr})]


def generate(spec: dict, view: PITView, tcal: TradingCalendar) -> List[Signal]:
    """All signals of one hypothesis at one decision instant (the view's as_of)."""
    sid = spec["id"]
    if sid in STATE_FNS:
        return [s for pr in view.pairs for s in generate_daily_state(spec, view, tcal, pr)]
    if sid == "RS-1":
        return generate_rs1(spec, view, tcal)
    if sid == "SS-1":
        return generate_ss1(spec, view, tcal)
    if sid == "SS-2":
        return [s for pr in view.pairs for s in generate_ss2(spec, view, tcal, pr)]
    raise KeyError(sid)


def decision_instants(spec: dict, labels: List[date], tcal: TradingCalendar) -> List[pd.Timestamp]:
    """Candidate decision instants for a list of NY trading-day labels (the scan driver filters by data/sample window)."""
    sid, out = spec["id"], []
    for L in labels:
        if not tcal.is_trading_label(L):
            continue
        if sid in STATE_FNS and L.weekday() <= 3:
            out.append(cal.day_end_utc(L))
        elif sid == "RS-1" and L.weekday() == 0:
            out.append(cal.day_end_utc(L))
        elif sid == "SS-1" and L.weekday() <= 4:
            out.append(_london_instant(_london_date_of_label(L), spec["parameters"]["window_start_london"]))
        elif sid == "SS-2" and L.weekday() <= 4:
            out.append(_london_instant(_london_date_of_label(L), spec["parameters"]["formation_end_london"]))
    return out


def _london_date_of_label(L: date) -> date:
    """Calendar date (London) of the morning/midday of NY trading-day label L: the label date itself (the day ends 17:00 NY of L)."""
    return L


def direction_lookback_days(spec: dict) -> int:
    """Trading days of price increments whose realised values condition the SIGN of a signal. Used to exclude leaking days from the E_timing pool.
    Derived from the specification parameters, never tuned.

    Stage 1 pre-execution correction (stage1_protocol_v1.json, MR-1 investigation): a gate that is symmetric in sign when read alone can still carry
    directional information when it is CONJOINED with the direction-determining statistic. MR-1 requires |z3| >= 2 AND |z60| < 1; given a large 3-day
    move the 60-day gate forces the earlier increments of its window to offset the move, so those days' forward returns lean in the signal's own
    direction. The conditioning window of MR-1 is therefore the regime lookback (which contains the 3-day move), not only the move lookback."""
    p, sid = spec["parameters"], spec["id"]
    return {"TC-1": lambda: p["lookback_days"], "TC-2": lambda: p["trend_lookback_days"], "MR-1": lambda: max(p["move_lookback_days"], p["regime_lookback_days"]),
            "VB-1": lambda: p["channel_days"] + 1, "VB-2": lambda: 1}.get(sid, lambda: 0)()
