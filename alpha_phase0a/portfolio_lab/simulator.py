"""Monthly portfolio simulator: strategic weights x binary signals, monthly rebalancing to target, explicit costs, fees, cash returns and execution lag.

Timing convention: a signal formed at the end of month t is applied to the return of month t+1+lag_months (lag 0 = trade at the month-end close, the
literature convention; the pre-registered robustness case is a one-month delay). Portfolio value is rebalanced to target weights at the start of every
month; turnover is measured against the drifted weights. Transaction cost = turnover x half-spread (cash leg is free); fund charges accrue on invested
weights only. Costs are charged to the strategy and to the passive comparators with the same model, so differences are timing, not accounting.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class CostModel:
    half_spread_bps: Dict[str, float]        # one-way cost per unit of weight traded, per asset
    ter_bps: Dict[str, float]                # annual fund charge on invested weight
    scale: float = 1.0                       # transaction-cost multiplier (2.0 = doubled-cost stress); fund charges are not scaled

    def scaled(self, k: float) -> "CostModel":
        return CostModel(self.half_spread_bps, self.ter_bps, self.scale * k)


@dataclass
class SimResult:
    net: pd.Series
    gross: pd.Series
    costs: pd.Series
    fees: pd.Series
    turnover: pd.Series
    weights: pd.DataFrame          # includes a 'CASH' column
    exposure: pd.Series            # risky weight / strategic risky weight


def first_valid_month(signals: pd.DataFrame, lag_months: int = 0) -> pd.Period:
    applied = signals.shift(1 + lag_months)
    ok = applied.notna().all(axis=1)
    return applied.index[ok.values.argmax()] if ok.any() else None


def simulate(asset_returns: pd.DataFrame, cash: pd.Series, strategic: pd.Series, cost: CostModel,
             signals: Optional[pd.DataFrame] = None, lag_months: int = 0, start: Optional[pd.Period] = None,
             end: Optional[pd.Period] = None) -> SimResult:
    cols = list(strategic.index)
    if not np.isclose(strategic.sum(), 1.0) and strategic.sum() > 1.0 + 1e-12:
        raise ValueError("strategic weights sum above 1")
    R = asset_returns[cols]
    idx = R.index
    if signals is not None and start is None:
        fv = first_valid_month(signals[cols], lag_months)          # warm-up months are excluded, never imputed
        if fv is None:
            raise ValueError("no month has valid signals")
        start = fv
    if start is not None:
        idx = idx[idx >= start]
    if end is not None:
        idx = idx[idx <= end]
    if signals is None:
        S = pd.DataFrame(1.0, index=R.index, columns=cols)
    else:
        S = signals[cols].shift(1 + lag_months)
    S = S.loc[idx]
    if S.isna().any().any():
        raise ValueError("signals contain NaN inside the evaluation window (warm-up not excluded)")
    W = S.mul(strategic, axis=1)
    wcash = 1.0 - W.sum(axis=1)
    Rm, c = R.loc[idx], cash.loc[idx]
    n = len(idx)
    gross = np.zeros(n)
    turn = np.zeros(n)
    cst = np.zeros(n)
    fee = np.zeros(n)
    hs = np.array([cost.half_spread_bps.get(a, 0.0) for a in cols]) / 1e4 * cost.scale
    ter = np.array([cost.ter_bps.get(a, 0.0) for a in cols]) / 1e4 / 12.0
    prev = None
    allw = np.zeros((n, len(cols) + 1))
    for t in range(n):
        w = W.iloc[t].values.astype(float)
        wc = float(wcash.iloc[t])
        if prev is None:
            drift = w
        else:
            drift = prev
        dtraded = np.abs(w - drift)
        turn[t] = dtraded.sum()
        cst[t] = float((dtraded * hs).sum())
        fee[t] = float((w * ter).sum())
        gross[t] = float((w * Rm.iloc[t].values).sum() + wc * c.iloc[t])
        tot = 1.0 + gross[t]
        prev = w * (1.0 + Rm.iloc[t].values) / tot                 # drifted risky weights after the month (cash weight is the remainder)
        allw[t, :-1], allw[t, -1] = w, wc
    net = gross - cst - fee
    sw = float(strategic.sum())
    return SimResult(net=pd.Series(net, index=idx), gross=pd.Series(gross, index=idx), costs=pd.Series(cst, index=idx), fees=pd.Series(fee, index=idx),
                     turnover=pd.Series(turn, index=idx), weights=pd.DataFrame(allw, index=idx, columns=cols + ["CASH"]),
                     exposure=pd.Series(allw[:, :-1].sum(axis=1) / sw, index=idx))
