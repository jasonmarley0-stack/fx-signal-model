"""Portfolio performance metrics on monthly simple returns (all functions pure)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def ann_return(r: pd.Series) -> float:
    n = len(r)
    return float((1.0 + r).prod() ** (12.0 / n) - 1.0) if n else float("nan")


def ann_vol(r: pd.Series) -> float:
    return float(r.std(ddof=1) * np.sqrt(12.0))


def sharpe(r: pd.Series, cash: pd.Series) -> float:
    """Absolute Sharpe ratio of excess returns over cash (annualised). NOT an information ratio."""
    ex = (r - cash.loc[r.index]).astype(float)
    sd = ex.std(ddof=1)
    return float(ex.mean() / sd * np.sqrt(12.0)) if sd > 0 else float("nan")


def info_ratio(r: pd.Series, bench: pd.Series) -> float:
    """Information ratio of active (benchmark-relative) returns. Distinct from the Sharpe ratio."""
    d = (r - bench.loc[r.index]).astype(float)
    sd = d.std(ddof=1)
    return float(d.mean() / sd * np.sqrt(12.0)) if sd > 0 else float("nan")


def drawdown_path(r: pd.Series) -> pd.Series:
    w = (1.0 + r).cumprod()
    peak = np.maximum.accumulate(np.concatenate([[1.0], w.values]))[1:]
    return pd.Series(w.values / peak - 1.0, index=r.index)


def max_drawdown(r: pd.Series) -> float:
    """Maximum peak-to-trough decline of the monthly equity curve, as a positive fraction."""
    return float(-drawdown_path(r).min())


def worst_12m(r: pd.Series) -> float:
    roll = (1.0 + r).rolling(12).apply(np.prod, raw=True) - 1.0
    return float(roll.min())


def time_under_water(r: pd.Series) -> float:
    return float((drawdown_path(r) < -1e-12).mean())


def cvar(r: pd.Series, q: float = 0.05) -> float:
    cut = r.quantile(q)
    return float(r[r <= cut].mean())


def drawdown_episode(r: pd.Series):
    """(peak_period, trough_period) of the maximum drawdown."""
    dd = drawdown_path(r)
    trough = dd.idxmin()
    w = (1.0 + r).cumprod()
    peak_pos = int(np.argmax(np.concatenate([[1.0], w.loc[:trough].values])))
    peak = r.index[peak_pos - 1] if peak_pos > 0 else r.index[0]
    return peak, trough
