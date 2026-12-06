"""Writes ALPHA_R02_POWER_TABLE.csv: SCENARIO power and false-advance calculations for the R02 advancement criteria. No market data. Run from the repo root:
    .venv/bin/python alpha_phase0a/lab/tools/wp34_r02_power.py
Tracking error, true excess, Sharpe levels and correlations are scenario assumptions [A]. Three separate quantities are tabulated: (1) probability that the 90% lower
bound on annualised excess exceeds -1pp; (2) power of a benchmark-relative information-ratio test; (3) power of a Sharpe-ratio-difference test."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from alpha_phase0a.portfolio_lab import power  # noqa: E402

rows = []
for te in (0.03, 0.045, 0.06):
    for mu in (-0.01, 0.0, 0.01, 0.02):
        for yrs in (10, 20, 30, 50, 90):
            for de in (1.0, 1.5):
                rows.append({"quantity": "P(90% lower bound on annualised excess > -1pp)", "tracking_error": te, "true_excess": mu, "years": yrs, "design_effect": de,
                             "value": round(power.excess_bound_pass_prob(mu, te, yrs, de), 3), "kind": "closed form, normal approximation [A]"})
for ir in (0.0, 0.1, 0.2, 0.3, 0.5):
    for yrs in (10, 20, 30, 50, 90):
        rows.append({"quantity": "one-sided 10% power of information-ratio test", "tracking_error": "", "true_excess": "IR=%.1f" % ir, "years": yrs, "design_effect": 1.0,
                     "value": round(power.information_ratio_power(ir, yrs), 3), "kind": "closed form [A]"})
for d in (0.0, 0.1, 0.2):
    for rho in (0.8, 0.9):
        for yrs in (10, 20, 30, 50, 90):
            rows.append({"quantity": "one-sided 10% power of Sharpe-ratio-difference test (base Sharpe 0.4)", "tracking_error": "", "true_excess": "dSR=%.1f rho=%.1f" % (d, rho), "years": yrs,
                         "design_effect": 1.0, "value": round(power.sharpe_difference_power(d, rho, yrs), 3), "kind": "Jobson-Korkie type approximation [A]"})
for world in ("null_iid", "regime"):
    for variant in ("V1_MA10", "V2_SIGN12"):
        for yrs in (10, 20, 30, 50):
            r = power.simulated_rates(world, yrs * 12, 400, 20261206, variant)
            for k in ("p_drawdown_reduction_ge_25pct", "p_excess_point_ge_minus1pp", "p_net_sharpe_improved", "p_excess_lb90_gt_minus1pp", "p_advance_all_criteria"):
                rows.append({"quantity": f"{world}/{variant}: {k}", "tracking_error": "", "true_excess": "mean excess %.3f" % r["mean_excess_ann"], "years": yrs, "design_effect": "",
                             "value": round(float(r[k]), 3), "kind": "Monte Carlo on synthetic DGP, 400 reps, seed 20261206 (not market data)"})
with open(ROOT / "ALPHA_R02_POWER_TABLE.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(len(rows))
