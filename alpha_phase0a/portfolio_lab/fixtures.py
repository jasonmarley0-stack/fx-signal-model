"""Synthetic fixtures ONLY. No market data, no provider access. Every generator is seeded and documents its true parameters so tests can check
that the simulator and statistics recover them."""
from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd


def month_index(n: int, start: str = "2000-01") -> pd.PeriodIndex:
    return pd.period_range(start=start, periods=n, freq="M")


def iid_assets(n: int, mu_ann: Dict[str, float], vol_ann: Dict[str, float], seed: int, corr: float = 0.0, cash_ann: float = 0.02,
               start: str = "2000-01") -> Tuple[pd.DataFrame, pd.Series]:
    """Multivariate normal monthly arithmetic returns with a single common correlation; constant cash. No predictability by construction."""
    rng = np.random.default_rng(seed)
    names = list(mu_ann)
    k = len(names)
    c = np.full((k, k), corr)
    np.fill_diagonal(c, 1.0)
    sd = np.array([vol_ann[x] / np.sqrt(12.0) for x in names])
    cov = c * np.outer(sd, sd)
    mu = np.array([mu_ann[x] / 12.0 for x in names])
    r = rng.multivariate_normal(mu, cov, size=n)
    r = np.clip(r, -0.95, None)
    idx = month_index(n, start)
    return pd.DataFrame(r, index=idx, columns=names), pd.Series(cash_ann / 12.0, index=idx, name="CASH")


def regime_assets(n: int, seed: int, p_stay_bull: float = 0.97, p_stay_bear: float = 0.90, bull=(0.12, 0.12), bear=(-0.25, 0.28),
                  cash_ann: float = 0.02, start: str = "2000-01") -> Tuple[pd.DataFrame, pd.Series, np.ndarray]:
    """One risky asset with a persistent two-state regime (the stylised world in which a trend filter has an edge). Returns (assets, cash, state)."""
    rng = np.random.default_rng(seed)
    state = np.zeros(n, dtype=int)
    for t in range(1, n):
        stay = p_stay_bull if state[t - 1] == 0 else p_stay_bear
        state[t] = state[t - 1] if rng.random() < stay else 1 - state[t - 1]
    mu = np.where(state == 0, bull[0], bear[0]) / 12.0
    sd = np.where(state == 0, bull[1], bear[1]) / np.sqrt(12.0)
    r = np.clip(rng.normal(mu, sd), -0.95, None)
    idx = month_index(n, start)
    return pd.DataFrame({"EQ": r}, index=idx), pd.Series(cash_ann / 12.0, index=idx, name="CASH"), state


def handcrafted_up_then_down(up: int = 14, down: int = 14, up_r: float = 0.02, down_r: float = -0.03, start: str = "2000-01") -> pd.Series:
    """Deterministic series for hand-checkable signal tests."""
    r = np.r_[np.full(up, up_r), np.full(down, down_r)]
    return pd.Series(r, index=month_index(len(r), start), name="EQ")
