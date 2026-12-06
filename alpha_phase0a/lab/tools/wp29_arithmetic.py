"""WP29/WP30 feasibility arithmetic: portfolio-level power, probability of meeting all trade-based thresholds, and effective-independent-bet counts.
No market data are read and no strategy is tested. Run from the repo root:  .venv/bin/python alpha_phase0a/lab/tools/wp29_arithmetic.py
Everything printed is an assumption-driven calculation, not a result."""
import math
from statistics import NormalDist

import numpy as np

N = NormalDist()


def years_for_power(sr_per_year, power=0.8, alpha=0.05, two_sided=False):
    z = N.inv_cdf(1 - alpha / (2 if two_sided else 1)) + N.inv_cdf(power)
    return (z / sr_per_year) ** 2


def n_eff(n, rho):
    return n / (1 + (n - 1) * rho)


def pf_normal(mu):
    phi, Phi = N.pdf(mu), N.cdf(mu)
    gw = mu * Phi + phi
    gl = -mu * (1 - Phi) + phi
    return gw / gl


def mu_for_pf(pf):
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pf_normal(mid) < pf else (lo, mid)
    return (lo + hi) / 2


def prob_all_thresholds(true_pf, n=500, reps=20000, seed=7):
    """P(realised PF >= 1.30 AND one-sided p < 0.05 for mean > 0) in a sample of n effectively independent trades (normal trade returns; costs already netted)."""
    rng = np.random.default_rng(seed)
    mu = mu_for_pf(true_pf)
    x = rng.normal(mu, 1.0, size=(reps, n))
    gw = np.where(x > 0, x, 0).sum(1)
    gl = -np.where(x < 0, x, 0).sum(1)
    pf = gw / gl
    t = x.mean(1) / (x.std(1, ddof=1) / math.sqrt(n))
    return mu, float((pf >= 1.30).mean()), float((t > N.inv_cdf(0.95)).mean()), float(((pf >= 1.30) & (t > N.inv_cdf(0.95))).mean())


if __name__ == "__main__":
    print("== Portfolio-level: years of monthly data for 80% power (one-sided 5%; two-sided in brackets)")
    for s in (0.2, 0.3, 0.5, 0.75, 1.0):
        print(f"annual SR / IR {s:4.2f}: {years_for_power(s):6.1f} yrs  [{years_for_power(s, two_sided=True):6.1f}]")
    print("== Probability of satisfying ALL trade-based thresholds (ESS 500, PF>=1.30 realised, p<0.05) by TRUE PF (normal trades, costs netted)")
    for pf in (1.15, 1.30, 1.50, 2.00):
        mu, pP, pT, pB = prob_all_thresholds(pf)
        print(f"true PF {pf:4.2f}  mu/sd {mu:5.3f}  P(PF_hat>=1.3) {pP:5.2f}  P(p<.05) {pT:5.2f}  P(both) {pB:5.2f}")
    print("== Effective independent bets (N/(1+(N-1)rho))")
    for name, n, rhos in (("equity indices", 6, (0.6, 0.8)), ("energy", 5, (0.4, 0.7)), ("precious metals", 2, (0.6, 0.8)), ("agricultural", 6, (0.15, 0.35)),
                          ("govt bonds", 5, (0.4, 0.7)), ("FX 7 USD pairs", 7, (0.3, 0.7)), ("diversified 60 markets", 60, (0.10, 0.25)), ("100 stocks, one factor", 100, (0.2, 0.4))):
        print(f"{name:24s} N={n:3d}  N_eff {n_eff(n, rhos[1]):5.2f} .. {n_eff(n, rhos[0]):5.2f}")
