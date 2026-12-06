"""Power and false-advance analysis for the R02 advancement criteria. Everything here is a SCENARIO calculation on synthetic worlds, not an estimate from
market data. Sharpe-ratio power, information-ratio (benchmark-relative) power and drawdown-criterion power are computed separately."""
from __future__ import annotations

import math
from typing import Dict

import numpy as np
import pandas as pd

from .fixtures import iid_assets, regime_assets
from .metrics import max_drawdown, sharpe
from .rules import variant_signals
from .simulator import CostModel, simulate

Z90 = 1.2815515655446004


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def excess_bound_pass_prob(true_excess_ann: float, tracking_error_ann: float, years: float, design_effect: float = 1.0, margin: float = -0.01) -> float:
    """P(90% one-sided lower bound on annualised excess > margin) when the estimator is N(true, TE^2*DE/years). Closed form (normal approximation)."""
    se = tracking_error_ann * math.sqrt(design_effect / years)
    return 1.0 - norm_cdf((margin + Z90 * se - true_excess_ann) / se)


def years_for_bound_pass(true_excess_ann: float, tracking_error_ann: float, target: float = 0.8, design_effect: float = 1.0, margin: float = -0.01) -> float:
    """Smallest years (grid) with pass probability >= target, or inf when true_excess <= margin (the bound can never be passed with that probability)."""
    if true_excess_ann <= margin:
        return float("inf")
    for y in np.arange(1.0, 400.0, 0.5):
        if excess_bound_pass_prob(true_excess_ann, tracking_error_ann, float(y), design_effect, margin) >= target:
            return float(y)
    return float("inf")


def information_ratio_power(true_ir: float, years: float, alpha: float = 0.10) -> float:
    """One-sided power of a t-style test that the IR > 0: P(Z > z_alpha - IR*sqrt(years)). IR is (annualised excess)/(tracking error)."""
    z_alpha = {0.10: Z90, 0.05: 1.6448536269514722}[alpha]
    return 1.0 - norm_cdf(z_alpha - true_ir * math.sqrt(years))


def sharpe_difference_power(true_sr_diff: float, corr: float, years: float, alpha: float = 0.10, sr_level: float = 0.4) -> float:
    """Approximate power for a Sharpe-ratio difference of two correlated strategies (Jobson-Korkie type, iid normal approximation).
    Var(SR1-SR2) ~ [2(1-rho) + 0.5*(SR1^2 + SR2^2 - 2*rho^2*SR1*SR2)] / years  with annualised SRs."""
    s1 = sr_level + true_sr_diff
    s2 = sr_level
    var = (2.0 * (1.0 - corr) + 0.5 * (s1 ** 2 + s2 ** 2 - 2.0 * corr ** 2 * s1 * s2)) / years
    z_alpha = {0.10: Z90, 0.05: 1.6448536269514722}[alpha]
    return 1.0 - norm_cdf(z_alpha - true_sr_diff / math.sqrt(var))


def simulated_rates(world: str, n_months: int, reps: int, seed: int, variant: str = "V1_MA10", strategic: float = 1.0,
                    cost: CostModel = None) -> Dict[str, float]:
    """Monte Carlo on one synthetic world with a single risky asset against cash. For each rep compute the point-estimate criteria of the advancement rule
    that do not need a bootstrap (drawdown reduction >= 25%, annualised excess >= -1pp, higher net Sharpe) plus the analytic 90% excess bound.
    world='null_iid': returns are unpredictable, so any 'advance' is a false advance. world='regime': persistent bear regimes, the stylised case where the
    rule can help. This is a property of the DGP, not a forecast of real markets."""
    cost = cost or CostModel({"EQ": 5.0}, {"EQ": 10.0})
    rng = np.random.default_rng(seed)
    adv = ddpass = exc_pass = sr_pass = bound_pass = 0
    n_ok = 0
    exs = []
    for _ in range(reps):
        s = int(rng.integers(0, 2 ** 31 - 1))
        if world == "null_iid":
            assets, cash = iid_assets(n_months, {"EQ": 0.07}, {"EQ": 0.16}, s)[:2]
        elif world == "regime":
            assets, cash, _st = regime_assets(n_months, s)
        else:
            raise ValueError(world)
        strat = pd.Series({"EQ": strategic})
        sig = variant_signals(assets, cash, variant)
        base = simulate(assets, cash, strat, cost)
        ov = simulate(assets, cash, strat, cost, signals=sig)
        d = (ov.net - base.net.loc[ov.net.index])
        if len(d) < 24:
            continue
        n_ok += 1
        mb, mo = max_drawdown(base.net.loc[ov.net.index]), max_drawdown(ov.net)
        dd = 1.0 - mo / mb if mb > 0 else 0.0
        ex = 12.0 * d.mean()
        exs.append(ex)
        se = 12.0 * d.std(ddof=1) / math.sqrt(len(d))
        ok_dd, ok_ex = dd >= 0.25, ex >= -0.01
        ok_sr = sharpe(ov.net, cash.loc[ov.net.index]) > sharpe(base.net.loc[ov.net.index], cash.loc[ov.net.index])
        ok_bound = (ex - Z90 * se) > -0.01
        ddpass += ok_dd; exc_pass += ok_ex; sr_pass += ok_sr; bound_pass += ok_bound
        adv += ok_dd and ok_ex and ok_sr and ok_bound
    n = max(n_ok, 1)
    return {"world": world, "variant": variant, "years": n_months / 12.0, "reps": n_ok, "p_drawdown_reduction_ge_25pct": ddpass / n,
            "p_excess_point_ge_minus1pp": exc_pass / n, "p_net_sharpe_improved": sr_pass / n, "p_excess_lb90_gt_minus1pp": bound_pass / n,
            "p_advance_all_criteria": adv / n, "mean_excess_ann": float(np.mean(exs)) if exs else float("nan")}
