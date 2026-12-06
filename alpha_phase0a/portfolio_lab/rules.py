"""The two registered R02 trend filters, defined exactly. Signals are formed at month-end t from information available at that month-end only and are
applied to month t+1 (plus any execution lag) by the simulator. Warm-up months are NaN, never silently zero."""
from __future__ import annotations

import numpy as np
import pandas as pd


def total_return_index(returns: pd.Series) -> pd.Series:
    return (1.0 + returns).cumprod()


def ma_signal(returns: pd.Series, months: int = 10) -> pd.Series:
    """Variant V1 (Faber): 1 if the month-end total-return index is above the simple mean of the last `months` month-end levels INCLUDING the current one."""
    lvl = total_return_index(returns)
    ma = lvl.rolling(months).mean()
    sig = (lvl > ma).astype(float)
    sig[ma.isna()] = np.nan
    return sig


def sign_signal(returns: pd.Series, cash: pd.Series, months: int = 12) -> pd.Series:
    """Variant V2 (time-series momentum sign): 1 if the compounded asset return over the last `months` months exceeds the compounded cash return
    (excess return over cash > 0)."""
    a = (1.0 + returns).rolling(months).apply(np.prod, raw=True)
    c = (1.0 + cash).rolling(months).apply(np.prod, raw=True)
    sig = (a > c).astype(float)
    sig[a.isna() | c.isna()] = np.nan
    return sig


def variant_signals(asset_returns: pd.DataFrame, cash: pd.Series, variant: str) -> pd.DataFrame:
    if variant == "V1_MA10":
        return pd.DataFrame({c: ma_signal(asset_returns[c], 10) for c in asset_returns.columns})
    if variant == "V2_SIGN12":
        return pd.DataFrame({c: sign_signal(asset_returns[c], cash, 12) for c in asset_returns.columns})
    raise ValueError(f"unregistered variant {variant}")
