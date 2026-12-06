"""WP36: (a) R20 Stage 0 power by evaluation window; (b) R02 power under the combined four-test Holm family; (c) bond-construction test vectors.
Normal approximations, scenarios not estimates. Writes ALPHA_R20_STAGE0_POWER.csv, ALPHA_R02_POWER_TABLE_V3.csv, ALPHA_R02_BOND_CONSTRUCTION_TEST_VECTORS.csv.
Run from the repo root: .venv/bin/python alpha_phase0a/lab/tools/wp36_stage0_and_holm_power.py"""
import csv, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
Phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
Z90 = 1.645

# ---------- (a) R20 Stage 0. Published Newey-West t-statistics (Gao et al. Table 1 and 4), scaled by sqrt(n / n0) [A: the sampling variance of the HAC t scales with 1/n].
ref = {  # name: (t0, n0 trading days approx.)
    "slope_whole_sample_t4.08": (4.08, 5285),
    "slope_excl_crisis_t3.38": (3.38, 4890),
    "timing_return_eta_r1_t4.36": (4.36, 5285),
}
windows = {  # approximate NYSE trading days
    "2000-2013 reproduction": 3522, "2014-2017 extension": 1006, "2018-2022 primary": 1257, "2014-2022 pooled (secondary)": 2263,
    "2023-2026-11 reserved (not for use now)": 987,
}
rows = []
for rname, (t0, n0) in ref.items():
    for wname, n in windows.items():
        s = t0 * math.sqrt(n / n0)   # expected t if the true effect equals the published full-sample effect
        for f in (1.0, 0.75, 0.5, 0.25, 0.0):
            m = f * s
            p_pos = 1 - Phi(Z90 - m)                                 # lower 90% bound above zero
            thr_persist = max(Z90, 0.5 * s)                          # PERSISTS: L>0 and slope >= half of the baseline
            p_persist = 1 - Phi(thr_persist - m)
            p_decay = Phi(0.5 * s - Z90 - m)                         # DEMONSTRATED_DECAY: upper bound below half of the baseline
            p_imp = 1 - p_persist - p_decay
            rows.append([rname, wname, n, round(s, 2), f, round(m, 2), round(p_pos, 3), round(p_persist, 3), round(p_decay, 3), round(p_imp, 3),
                         round(1.645 / s, 2)])
with open(ROOT / "ALPHA_R20_STAGE0_POWER.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["reference_statistic", "window", "approx_trading_days", "expected_t_if_effect_equals_published", "true_effect_fraction_of_baseline",
                "expected_t_at_fraction", "P_lower90_bound_above_zero", "P_PERSISTS", "P_DEMONSTRATED_DECAY", "P_IMPRECISE",
                "ci90_half_width_in_units_of_baseline_effect"])
    w.writerows(rows)

# ---------- (b) R02 power, combined four-test Holm family (two variants x {non-inferiority at -1pp, superiority at 0})
rng = np.random.default_rng(20261206)
SE = 4.5 / math.sqrt(16)      # pp; tracking error 4.5% a year, 16 years of monthly data [A]
rho = 0.8                      # correlation of the two variants' excess-return estimates [A]
N = 200000
cov = np.array([[1, rho], [rho, 1]]) * SE ** 2
from math import erf
def sf(z):  # vectorised 1-Phi
    return 0.5 * (1 - np.vectorize(erf)(z / math.sqrt(2)))
out = []
for mu in (-2.0, -1.0, 0.0, 1.0, 2.0):
    x = rng.multivariate_normal([mu, mu], cov, size=N)
    pNI = sf((x + 1.0) / SE)         # H0: excess <= -1pp
    pSU = sf(x / SE)                 # H0: excess <= 0
    P = np.stack([pNI[:, 0], pNI[:, 1], pSU[:, 0], pSU[:, 1]], axis=1)
    order = np.argsort(P, axis=1)
    Ps = np.take_along_axis(P, order, axis=1)
    thr = 0.10 / np.array([4, 3, 2, 1])
    rej_sorted = np.zeros_like(Ps, dtype=bool)
    alive = np.ones(N, dtype=bool)
    for k in range(4):
        alive = alive & (Ps[:, k] <= thr[k])
        rej_sorted[:, k] = alive
    rej = np.zeros_like(rej_sorted)
    np.put_along_axis(rej, order, rej_sorted, axis=1)
    ni_unadj = (pNI[:, 0] <= 0.10).mean()
    # Holm over two NI tests only
    ni_holm2 = ((pNI[:, 0] <= 0.05) | ((pNI[:, 0] <= 0.10) & (pNI[:, 1] <= 0.05))).mean()   # exact Holm for two tests
    out.append([mu, round(ni_unadj, 3), round(ni_holm2, 3), round(rej[:, 0].mean(), 3), round(rej[:, 2].mean(), 3), round((rej[:, 0] & rej[:, 2]).mean(), 3)])
with open(ROOT / "ALPHA_R02_POWER_TABLE_V3.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["true_annualised_excess_pp", "P_C3_unadjusted_90pct_one_sided", "P_C3_Holm_over_2_variants_NI_only", "P_C3_Holm_over_combined_4_tests",
                "P_RE2_superiority_Holm_over_combined_4_tests", "P_both_C3_and_RE2_Holm4"])
    w.writerows(out)
    w.writerow([])
    w.writerow(["assumptions", "SE=4.5%/sqrt(16)=1.125pp; variants' estimates correlated 0.8 [A]; normal approximation; Monte Carlo 200000 draws; P segment only (16 years); non-inferiority margin -1pp; alpha 0.10"])

# ---------- (c) bond construction test vectors: 10-year par bond bought at par at month-end t-1 with coupon c, valued at month-end t at yield y.
def bond_return(c, y, n_periods=20, frac=5 / 6):
    """Dirty price after one month (one sixth of a semiannual period) per 1 of par, 20 coupons, first coupon in `frac` periods; discount at semiannual yield y/2."""
    d = 1 + y / 2
    price = sum((c / 2) / d ** (frac + k) for k in range(n_periods)) + 1 / d ** (frac + n_periods - 1)
    return price - 1
vec = []
for c, y in [(0.04, 0.04), (0.04, 0.05), (0.04, 0.03), (0.0, 0.0), (0.02, 0.025), (0.06, 0.045), (0.03, 0.06)]:
    vec.append([c, y, round(bond_return(c, y), 10)])
with open(ROOT / "ALPHA_R02_BOND_CONSTRUCTION_TEST_VECTORS.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["coupon_prev_month_end_yield", "yield_this_month_end", "monthly_total_return_dirty_price_minus_1"])
    w.writerows(vec)
print("done"); print(out)
