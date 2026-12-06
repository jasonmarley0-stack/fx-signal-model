"""Pure reporting functions for the Stage 1 historical screen (management conditions at Gate F acceptance). No file or network access.

Power / minimum detectable effect (MDE) use the normal approximation to the bootstrap distribution of the mean paired difference,
Delta_hat ~ N(Delta, se^2) with se = the null-centred bootstrap's SD at the primary block length (so dependence is already in se).
All cost quantities are PRELIMINARY, SPREAD-ONLY scenario quantities on ASSUMED spreads (see stage1_protocol_v1.json); not observed costs.
"""
from __future__ import annotations

import math
from typing import Dict, Iterable, List, Optional, Sequence

import numpy as np

Z80 = 0.8416212335729143            # standard normal quantile of 0.80
SCENARIO_MULTIPLES = (0.5, 1.0, 2.0)


class MissingCostInputs(ValueError):
    """Raised instead of silently skipping the economic screen when a pair has no complete, finite cost-scenario input."""


def norm_ppf(p: float) -> float:
    """Inverse standard normal CDF (Acklam's rational approximation refined by one Halley step); no scipy."""
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    lo, hi = 0.02425, 1 - 0.02425
    if p < lo:
        q = math.sqrt(-2 * math.log(p))
        x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    elif p > hi:
        q = math.sqrt(-2 * math.log(1 - p))
        x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    else:
        q = p - 0.5
        r = q * q
        x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    e = 0.5 * math.erfc(-x / math.sqrt(2)) - p
    u = e * math.sqrt(2 * math.pi) * math.exp(x * x / 2)
    return x - u / (1 + x * u / 2)


def norm_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2))


def mde(se: float, alpha: float, power: float = 0.80) -> float:
    """Smallest true mean paired difference (R) detected with the given power by a two-sided test at level alpha."""
    if not (np.isfinite(se) and se > 0):
        return float("nan")
    return (norm_ppf(1 - alpha / 2) + norm_ppf(power)) * se


def power_at(delta: float, se: float, alpha: float) -> float:
    if not (np.isfinite(se) and se > 0 and np.isfinite(delta)):
        return float("nan")
    z = norm_ppf(1 - alpha / 2)
    return norm_cdf(delta / se - z) + norm_cdf(-delta / se - z)


def power_block(se: float, cost_r: float, family: int = 8, alpha: float = 0.05) -> Dict[str, float]:
    """MDE and power at the unadjusted level and at the Bonferroni level alpha/family (Holm's strictest step, the level the best p must meet)."""
    a_h = alpha / family
    return {"se_delta": se, "mde_unadjusted_R": mde(se, alpha), "mde_holm_strictest_R": mde(se, a_h),
            "power_at_cost_unadjusted": power_at(cost_r, se, alpha) if np.isfinite(cost_r) else float("nan"),
            "power_at_cost_holm_strictest": power_at(cost_r, se, a_h) if np.isfinite(cost_r) else float("nan"),
            "power_at_0p10R_unadjusted": power_at(0.10, se, alpha), "power_at_0p10R_holm_strictest": power_at(0.10, se, a_h)}


def absence_evidence(ci_low: float, ci_high: float, cost_r: float) -> str:
    """Frozen wording rule. A non-significant result is 'NOT_ESTABLISHED' (a failure to establish a positive effect). It becomes
    'EXCLUDES_EFFECT_ABOVE_COST' only if the upper end of the 95% interval of the paired difference lies below the preliminary spread cost per trade,
    i.e. even the optimistic end of the data could not pay for the (assumed) spread. It never means 'no edge exists'."""
    if not (np.isfinite(ci_high) and np.isfinite(cost_r)):
        return "NOT_ASSESSABLE"
    return "EXCLUDES_EFFECT_ABOVE_COST" if ci_high < cost_r else "NOT_ESTABLISHED_DOES_NOT_EXCLUDE_EFFECT_ABOVE_COST"


def missingness(rows: Sequence[dict], resolved_label: str = "RESOLVED") -> Dict[str, float]:
    """Reconcile EVERY accepted signal into exactly one population and give scenario (not bound) sensitivities.

    accepted = with_d + resolved_no_benchmark + unresolved + missed_entry + excluded_boundary
    Missing-d population M = unresolved + resolved_no_benchmark. MISSED_ENTRY (closure-evidenced: no trade exists) and EXCLUDED_BOUNDARY (design purge)
    are reported but are not in M. Scenarios assign every member of M a paired difference of -1R / +1R (labelled assumptions, not guaranteed
    bounds: a difference can be outside +-1R) or the observed mean ('missing at random'); tipping_mean_d is the mean d the missing population
    would need for the scenario mean to be exactly 0 (NaN if M is empty)."""
    unres = ("UNRESOLVED_ENTRY_GAP", "UNRESOLVED_EXIT_GAP", "UNRESOLVED_EXIT_NO_BAR")
    c = {"accepted": len(rows), "with_d": 0, "resolved_no_benchmark": 0, "unresolved": 0, "missed_entry": 0, "excluded_boundary": 0}
    s = 0.0
    for r in rows:
        cat = r["category"]
        if cat == resolved_label:
            d = r["d"]
            if d is not None and np.isfinite(d):
                c["with_d"] += 1
                s += float(d)
            else:
                c["resolved_no_benchmark"] += 1
        elif cat in unres:
            c["unresolved"] += 1
        elif cat == "MISSED_ENTRY":
            c["missed_entry"] += 1
        elif cat == "EXCLUDED_BOUNDARY":
            c["excluded_boundary"] += 1
        else:
            raise ValueError(f"unknown outcome category {cat!r}")
    assert sum(c[k] for k in ("with_d", "resolved_no_benchmark", "unresolved", "missed_entry", "excluded_boundary")) == c["accepted"]
    m = c["unresolved"] + c["resolved_no_benchmark"]
    n = c["with_d"] + m
    obs = s / c["with_d"] if c["with_d"] else float("nan")
    out = dict(c, missing_population=m, sum_d=s, observed_mean_d=obs,
               scenario_minus1R_mean_d=(s - m) / n if n else float("nan"), scenario_plus1R_mean_d=(s + m) / n if n else float("nan"),
               scenario_missing_at_random_mean_d=obs, tipping_mean_d=(-s / m) if m else float("nan"),
               note="scenarios, not bounds: a missing paired difference can lie outside +-1R")
    return out


def return_distribution(r: Sequence[float]) -> Dict[str, float]:
    x = np.asarray([v for v in r if np.isfinite(v)], dtype=float)
    if len(x) == 0:
        return {k: float("nan") for k in ("n", "mean", "median", "sd", "p05", "p25", "p75", "p95", "min", "max", "accuracy", "mean_favourable", "mean_adverse", "payoff_ratio", "share_zero")}
    pos, neg = x[x > 0], x[x < 0]
    return {"n": len(x), "mean": float(x.mean()), "median": float(np.median(x)), "sd": float(x.std(ddof=1)) if len(x) > 1 else float("nan"),
            "p05": float(np.percentile(x, 5)), "p25": float(np.percentile(x, 25)), "p75": float(np.percentile(x, 75)), "p95": float(np.percentile(x, 95)),
            "min": float(x.min()), "max": float(x.max()), "accuracy": float((x > 0).mean()),
            "mean_favourable": float(pos.mean()) if len(pos) else float("nan"), "mean_adverse": float(neg.mean()) if len(neg) else float("nan"),
            "payoff_ratio": float(pos.mean() / -neg.mean()) if len(pos) and len(neg) else float("nan"), "share_zero": float((x == 0).mean())}


def complete_cost_inputs(spreads: Dict[str, float], pairs: Iterable[str]) -> List[str]:
    """Return the pairs whose scenario spread is missing, non-finite or non-positive."""
    return sorted(p for p in set(pairs) if not (p in spreads and isinstance(spreads[p], (int, float)) and np.isfinite(spreads[p]) and spreads[p] > 0))


def cost_scenarios(rows: Sequence[dict], spreads: Dict[str, float], multiples: Sequence[float] = SCENARIO_MULTIPLES) -> Dict[str, float]:
    """Mean spread cost per RESOLVED trade in R (full spread / risk unit D) under each scenario multiple, the preliminary net mean R and the
    break-even multiple of the primary (1x) scenario. Raises MissingCostInputs if any traded pair lacks a complete finite input."""
    res = [r for r in rows if r["category"] == "RESOLVED"]
    miss = complete_cost_inputs(spreads, {r["pair"] for r in res})
    if miss:
        raise MissingCostInputs(f"no complete finite cost-scenario input for pair(s) {miss}")
    gross = float(np.mean([r["gross_r"] for r in res])) if res else float("nan")
    out: Dict[str, float] = {"gross_mean_R": gross}
    for m in multiples:
        c = float(np.mean([m * spreads[r["pair"]] / r["risk_unit"] for r in res])) if res else float("nan")
        out[f"cost_R_{m:g}x"] = c
        out[f"net_mean_R_{m:g}x"] = gross - c
    c1 = out["cost_R_1x"]
    out["breakeven_multiple_of_1x"] = gross / c1 if (np.isfinite(c1) and c1 > 0) else float("nan")
    return out


def signal_frequency(rows: Sequence[dict], first: str, last_exclusive: str) -> Dict[str, object]:
    """Accepted and resolved signals per calendar year and per month (mean over the window's months), by decision date."""
    import pandas as pd
    years = (pd.Timestamp(last_exclusive) - pd.Timestamp(first)).days / 365.25
    months = years * 12
    by_year: Dict[int, int] = {}
    for r in rows:
        y = int(str(r["label"])[:4])
        by_year[y] = by_year.get(y, 0) + 1
    res = sum(1 for r in rows if r["category"] == "RESOLVED")
    return {"window_years": years, "accepted_per_year": len(rows) / years, "resolved_per_year": res / years,
            "accepted_per_month": len(rows) / months, "resolved_per_month": res / months, "accepted_by_year": dict(sorted(by_year.items()))}


def qualification_duration(resolved_per_year: float, design_effect: float, target_ess: float = 500.0) -> Dict[str, float]:
    """Years of prospective trading for `target_ess` effective trades at the MEASURED historical frequency: target * DE / resolved_per_year.
    The three design-effect scenarios are the Stage 1 measured n/ESS (floored at 1), 1.0 (independent), and twice the measured value. A lower bound:
    assumes every historical frequency persists and every signal resolves; the net-R design effect may differ from the gross paired-difference one."""
    if not (np.isfinite(resolved_per_year) and resolved_per_year > 0):
        return {"years_de_measured": float("nan"), "years_de_1": float("nan"), "years_de_2x": float("nan"), "design_effect_used": float("nan")}
    de = max(1.0, design_effect) if np.isfinite(design_effect) else float("nan")
    return {"design_effect_used": de, "years_de_1": target_ess / resolved_per_year, "years_de_measured": target_ess * de / resolved_per_year, "years_de_2x": target_ess * 2 * de / resolved_per_year}
