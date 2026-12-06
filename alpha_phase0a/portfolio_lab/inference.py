"""Inference for portfolio studies: paired circular block bootstrap on monthly differences. Sharpe ratios, information ratios and benchmark-relative
power are kept distinct. Reuses the validated null-centred test from lab.stats for p-values; percentile intervals for non-linear statistics (drawdown
ratio, Sharpe difference) use the same paired resampling indices for both series.

Known limitation (pre-registered): a block bootstrap with blocks of 6-24 months cannot reproduce drawdown episodes longer than the block, so drawdown
intervals describe sampling variability under the block assumption only, and are reported with that caveat.
"""
from __future__ import annotations

import math
from typing import Callable, Dict, Sequence

import numpy as np
import pandas as pd

from alpha_phase0a.lab.stats import paired_block_test
from alpha_phase0a.multiple_testing import holm

from .metrics import max_drawdown


def circular_block_indices(n: int, block: int, B: int, rng: np.random.Generator) -> np.ndarray:
    block = max(1, min(block, n))
    m = int(math.ceil(n / block))
    starts = rng.integers(0, n, size=(B, m))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(B, m * block)[:, :n] % n
    return idx


def paired_bootstrap(a: np.ndarray, b: np.ndarray, stat: Callable[[np.ndarray, np.ndarray], float], block: int, B: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    idx = circular_block_indices(len(a), block, B, rng)
    return np.array([stat(a[i], b[i]) for i in idx])


def excess_return_test(overlay: pd.Series, comparator: pd.Series, margin: float = -0.01, block: int = 12, B: int = 5000, seed: int = 20261206) -> Dict[str, float]:
    """Annualised arithmetic excess return (x12 of the mean monthly difference), its 90% one-sided lower bound, and the one-sided p-value for
    H0: annualised excess <= margin (computed with the repository's null-centred paired block test on d - margin/12)."""
    d = (overlay - comparator.loc[overlay.index]).values.astype(float)
    n = len(d)
    mean_ann = 12.0 * float(d.mean())
    boot = paired_bootstrap(d, d, lambda x, y: 12.0 * x.mean(), block, B, seed)
    lb90 = float(np.percentile(boot, 10.0))
    ub90 = float(np.percentile(boot, 90.0))
    t = paired_block_test(np.arange(n), d - margin / 12.0, block, n_resamples=B, seed=seed)
    return {"n_months": n, "excess_ann": mean_ann, "lb90": lb90, "ub90": ub90, "p_margin_upper": float(t["p_upper"]), "ess": float(t["ess"]),
            "design_effect": float(t["design_effect"]), "status": t["status"], "block_months": block}


def drawdown_reduction(overlay: np.ndarray, matched: np.ndarray) -> float:
    mo = max_drawdown(pd.Series(overlay))
    mm = max_drawdown(pd.Series(matched))
    return float(1.0 - mo / mm) if mm > 0 else float("nan")


def drawdown_reduction_ci(overlay: pd.Series, matched: pd.Series, block: int = 24, B: int = 2000, seed: int = 20261206) -> Dict[str, float]:
    a, b = overlay.values.astype(float), matched.loc[overlay.index].values.astype(float)
    pt = drawdown_reduction(a, b)
    boot = paired_bootstrap(a, b, drawdown_reduction, block, B, seed)
    boot = boot[np.isfinite(boot)]
    return {"point": pt, "lo90": float(np.percentile(boot, 5)), "hi90": float(np.percentile(boot, 95)), "block_months": block}


def _sr(x: np.ndarray) -> float:
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(12.0)) if sd > 0 else float("nan")


def sharpe_difference_ci(overlay: pd.Series, matched: pd.Series, cash: pd.Series, block: int = 12, B: int = 2000, seed: int = 20261206) -> Dict[str, float]:
    a = (overlay - cash.loc[overlay.index]).values.astype(float)
    b = (matched.loc[overlay.index] - cash.loc[overlay.index]).values.astype(float)
    pt = _sr(a) - _sr(b)
    boot = paired_bootstrap(a, b, lambda x, y: _sr(x) - _sr(y), block, B, seed)
    boot = boot[np.isfinite(boot)]
    return {"point": pt, "lo90": float(np.percentile(boot, 5)), "hi90": float(np.percentile(boot, 95)), "block_months": block}


def holm_across_variants(p_by_variant: Dict[str, float]) -> Dict[str, float]:
    names = list(p_by_variant)
    adj = holm([p_by_variant[k] for k in names])
    return dict(zip(names, adj))
