"""R02 study orchestration. By design this module cannot run on real data in this repository state: `run_study` requires an approved, hash-matched
frozen specification and a SegmentGuard, and there is no code path that loads files. It is exercised on synthetic fixtures only."""
from __future__ import annotations

from typing import Dict

import pandas as pd

from .attribution import decompose
from .inference import (drawdown_reduction_ci, excess_return_test, holm_across_variants, sharpe_difference_ci)
from .metrics import max_drawdown
from .rules import variant_signals
from .segments import SegmentGuard
from .simulator import CostModel, simulate

CRITERIA = {"dd_reduction_min": 0.25, "excess_margin_ann": -0.01, "lb_confidence": 0.90}


def classify(dd_point: float, excess_point: float, sharpe_diff_point: float, excess_lb90: float, excess_ub90: float, stress_pass: bool, concentration_ok: bool,
             crit: dict = CRITERIA) -> str:
    """ADVANCE only if every criterion passes. DO_NOT_ADVANCE if a point-estimate criterion fails or the 90% upper bound of excess is below the margin.
    INCONCLUSIVE if all point estimates pass but the lower bound (or stress/concentration check) is not cleared. Mirrors the pre-registered rule."""
    m = crit["excess_margin_ann"]
    point_ok = dd_point >= crit["dd_reduction_min"] and excess_point >= m and sharpe_diff_point > 0
    if not point_ok or excess_ub90 < m:
        return "DO_NOT_ADVANCE"
    if excess_lb90 > m and stress_pass and concentration_ok:
        return "ADVANCE"
    return "INCONCLUSIVE"


def run_variant(assets: pd.DataFrame, cash: pd.Series, strategic: pd.Series, reference_weights: pd.Series, cost: CostModel, variant: str,
                start=None, end=None, block: int = 12, B: int = 2000, seed: int = 20261206) -> Dict[str, object]:
    sig = variant_signals(assets, cash, variant)
    ov = simulate(assets, cash, strategic, cost, signals=sig, start=start, end=end)
    ma = simulate(assets, cash, strategic, cost, start=ov.net.index[0], end=ov.net.index[-1])
    ref = simulate(assets, cash, reference_weights, cost, start=ov.net.index[0], end=ov.net.index[-1])
    ov2 = simulate(assets, cash, strategic, cost.scaled(2.0), signals=sig, start=ov.net.index[0], end=ov.net.index[-1])
    ma2 = simulate(assets, cash, strategic, cost.scaled(2.0), start=ov.net.index[0], end=ov.net.index[-1])
    ovl = simulate(assets, cash, strategic, cost, signals=sig, lag_months=1, end=ov.net.index[-1])      # window starts one month later (warm-up)
    mal = simulate(assets, cash, strategic, cost, start=ovl.net.index[0], end=ovl.net.index[-1])
    exc = excess_return_test(ov.net, ma.net, block=block, B=B, seed=seed)
    ddc = drawdown_reduction_ci(ov.net, ma.net, B=B, seed=seed)
    shc = sharpe_difference_ci(ov.net, ma.net, cash, B=B, seed=seed)
    stress = (12 * (ov2.net - ma2.net).mean() >= -0.01) and (12 * (ovl.net - mal.net).mean() >= -0.01)
    return {"variant": variant, "months": len(ov.net), "excess": exc, "drawdown_reduction": ddc, "sharpe_diff": shc, "attribution": decompose(ov, ma, ref, cash),
            "stress_pass": bool(stress), "mdd_overlay": max_drawdown(ov.net), "mdd_matched": max_drawdown(ma.net)}


def run_study(guard: SegmentGuard, spec_hash: str, segment_name: str, *args, **kwargs):
    """Gatekeeper wrapper: the segment must be authorised under the approved spec hash before any statistic is computed on it."""
    guard.authorise(segment_name, spec_hash, confirm_once=kwargs.pop("confirm_once", False))
    return run_variant(*args, **kwargs)
