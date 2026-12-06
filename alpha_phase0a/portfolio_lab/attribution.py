"""Contribution of asset allocation, market exposure, volatility reduction and active timing (all pre-registered diagnostics).

Reference R = simple diversified passive benchmark; M = matched passive (same assets and strategic weights as the overlay); O = overlay; E = exposure-matched
static blend f*M + (1-f)*cash with f = the overlay's average invested fraction. Annualised arithmetic means (x12) add exactly:
    O - R  =  (M - R) allocation  +  (E - M) market exposure  +  (O - E) active timing (net of the overlay's extra costs).
Active timing is the only component that credits the rule itself; a drawdown reduction that E reproduces is exposure, not timing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .metrics import ann_vol, max_drawdown
from .simulator import SimResult


def decompose(overlay: SimResult, matched: SimResult, reference: SimResult, cash: pd.Series) -> dict:
    idx = overlay.net.index
    f = float(overlay.exposure.mean())
    e = f * matched.net + (1.0 - f) * cash.loc[idx]
    m12 = lambda s: 12.0 * float(s.mean())
    alloc = m12(matched.net) - m12(reference.net.loc[idx])
    expo = m12(e) - m12(matched.net)
    timing = m12(overlay.net) - m12(e)
    total = m12(overlay.net) - m12(reference.net.loc[idx])
    assert abs(alloc + expo + timing - total) < 1e-10
    return {
        "avg_invested_fraction": f, "allocation_effect": alloc, "market_exposure_effect": expo, "active_timing_effect": timing, "total_vs_reference": total,
        "extra_cost_drag_vs_matched": 12.0 * float((overlay.costs - matched.costs).mean()),
        "vol": {"reference": ann_vol(reference.net.loc[idx]), "matched": ann_vol(matched.net), "exposure_matched_blend": ann_vol(e), "overlay": ann_vol(overlay.net)},
        "max_drawdown": {"reference": max_drawdown(reference.net.loc[idx]), "matched": max_drawdown(matched.net), "exposure_matched_blend": max_drawdown(e),
                         "overlay": max_drawdown(overlay.net)},
    }
