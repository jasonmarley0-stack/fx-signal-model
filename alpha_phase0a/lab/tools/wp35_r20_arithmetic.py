"""R20 desk arithmetic: cost-to-edge, net Sharpe scenarios and effective sample size for intraday index momentum. No market data are read.  Run from the repo root:
    .venv/bin/python alpha_phase0a/lab/tools/wp35_r20_arithmetic.py
Inputs: published gross edge (Gao et al. 2018, S&P 500 ETF 1993-2013: sign-timing 6.67% a year, standard deviation 6.19%, Sharpe 1.08); IG UK index CFD dealing spreads by
session (IG UK indices-trading-costs page dated 8 Sep 2026, described there as average dealing spreads, variable); index levels from news reports of 2-3 Dec 2026 (indicative [S]).
Every edge haircut, correlation and Sharpe below is a SCENARIO [A], not an estimate. Edge for non-US markets is unknown; the US edge is applied as a scenario only."""
import csv
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[3]
Z = NormalDist().inv_cdf(0.95) + NormalDist().inv_cdf(0.80)
EDGE_US_BP = 6.67 / 252 * 100            # 2.647 bp a day
SD_DAILY_BP = 6.19 / math.sqrt(252) * 100   # 39.0 bp a day (applied to every market as a scenario)
# market, index level [S], IG avg dealing spread in the last half-hour of the local session (points), session note
M = [("US 500", 7401.26, 0.4, "14:30-21:00 London: 0.4 (last half-hour 20:30-21:00)"),
     ("Germany 40", 25801.24, 1.4, "08:00-16:30 London: 1.4 (last half-hour 16:00-16:30)"),
     ("FTSE 100", 10924.10, 1.0, "08:00-16:30 London: 1 (last half-hour 16:00-16:30)"),
     ("Japan 225", 60632.73, 7.0, "00:30-21:15: 7 (spans the Tokyo close; wording of the table is broad)"),
     ("Hong Kong HS50", 22663.35, 8.0, "09:15-18:59 (GMT label on page): 8; HK close 16:00 HKT = 08:00 GMT: session label unclear"),
     ("Australia 200", 9066.10, 1.0, "10:00-16:00 Sydney: 1 (last half-hour 15:30-16:00)")]
rows = []
for name, lvl, sp, note in M:
    cost_bp = sp / lvl * 1e4
    for hair in (1.0, 0.5, 0.25):
        edge = EDGE_US_BP * hair
        net = edge - cost_bp
        sr = net / SD_DAILY_BP * math.sqrt(252)
        yrs = (Z / sr) ** 2 if sr > 0 else float("inf")
        rows.append({"market": name, "index_level_S": lvl, "ig_avg_spread_points": sp, "spread_bp_of_level": round(cost_bp, 3), "edge_haircut": hair, "gross_edge_bp_per_day_scenario": round(edge, 3),
                     "cost_to_edge": round(cost_bp / edge, 3), "net_edge_bp_per_day": round(net, 3), "net_sharpe_scenario": round(sr, 3), "years_80pct_power_single_market": "inf" if sr <= 0 else round(yrs, 1),
                     "break_even_spread_points": round(edge * lvl / 1e4, 2), "spread_session_note": note})
out = ROOT / "ALPHA_R20_FEASIBILITY_ARITHMETIC.csv"
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
# pooled panel: effective independent markets under assumed correlations of daily strategy returns
pool = []
for n in (1, 3, 6):
    for rho in (0.0, 0.1, 0.2, 0.3, 0.5):
        neff = n / (1 + (n - 1) * rho)
        for sr in (0.2, 0.3, 0.5, 0.8):
            yrs = (Z / (sr * math.sqrt(neff))) ** 2     # pooled equal-weight Sharpe grows as sqrt(neff) when every market has the same Sharpe
            pool.append({"markets": n, "assumed_corr_of_daily_strategy_returns": rho, "effective_independent_markets": round(neff, 2), "per_market_net_sharpe_scenario": sr,
                         "years_80pct_power_pooled": round(yrs, 1), "independent_daily_obs_per_year": round(neff * 250)})
with open(ROOT / "ALPHA_R20_EFFECTIVE_SAMPLE_SCENARIOS.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(pool[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(pool)
print("edge bp/day", round(EDGE_US_BP, 3), "sd bp/day", round(SD_DAILY_BP, 1), "z", round(Z, 3))
for r in rows:
    if r["edge_haircut"] in (1.0, 0.5):
        print(r["market"], r["edge_haircut"], "spread bp", r["spread_bp_of_level"], "c/e", r["cost_to_edge"], "net SR", r["net_sharpe_scenario"], "yrs", r["years_80pct_power_single_market"], "BE pts", r["break_even_spread_points"])
for p in pool:
    if p["markets"] == 6 and p["assumed_corr_of_daily_strategy_returns"] in (0.1, 0.3) and p["per_market_net_sharpe_scenario"] in (0.3, 0.5):
        print(p)
