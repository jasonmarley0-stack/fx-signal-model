"""WP27 feasibility arithmetic (no market data are read; no backtest). Writes ALPHA_NEXT_GENERATION_FEASIBILITY_MATRIX.csv from explicit assumptions.

    .venv/bin/python alpha_phase0a/lab/tools/wp27_feasibility.py

Every input is an assumption or a figure taken from a cited paper / from the completed Stage 1 outputs (stated in the 'basis' column). Ranges, not point estimates.
Definitions (per trade, effects in standard deviations of the per-trade return, 'delta'):
  PF 1.30 needs net expectancy E >= m*(PF-1)/(PF+1) = 0.1304*m where m = mean |trade return|; sd/m ~ 1.25-1.35 (normal 1.25; Stage 1 measured 1.33-1.35) -> delta_net_min ~ 0.097-0.104.
  delta_gross_min = delta_net_min + spread/sigma_trade.        power(delta, ESS, alpha) = Phi(delta*sqrt(ESS) - z_{1-alpha/2}).
  months_to_500 = 500*DE / resolved_per_month ;  historical ESS = resolved_per_month*54/DE (sample window 54 months).
"""
import csv
import math
from pathlib import Path
from statistics import NormalDist

N = NormalDist()
ROOT = Path(__file__).resolve().parents[3]
K_PF = (1.30 - 1) / (1.30 + 1)
D_NET = (K_PF / 1.35, K_PF / 1.25)                       # 0.0966 .. 0.1043
HIST_MONTHS = 54.0
ALPHA = 0.05 / 2                                          # a next-programme family of two


def power(delta, ess, alpha=ALPHA):
    return N.cdf(delta * math.sqrt(ess) - N.inv_cdf(1 - alpha / 2))


def ess_for_power(delta, pw=0.8, alpha=ALPHA):
    return ((N.inv_cdf(1 - alpha / 2) + N.inv_cdf(pw)) / delta) ** 2


# id, direction, timeframe, class, trades/month (lo,hi) pooled over <=7 USD pairs, DE (lo,hi), sigma_trade pips (lo,hi), spread pips (lo,hi), literature delta (lo,hi) or None, basis, data, ops, verdict
ROWS = [
    ("F1", "USD appreciation into / reversal after the Tokyo, ECB-Frankfurt and London fixes", "H1 (windows of 3-8 h)", "LITERATURE-SUPPORTED as a liquidity premium earned by dealers; client-market (liquidity-demanding) trader's cost-adjusted returns significantly negative (Krohn-Mueller-Whelan, J. Finance 2024)",
     (294, 441), (3.5, 6.0), (20, 25), (1.0, 2.0), (0.03, 0.064),
     "events 2-3 fixes x 21 days x 7 pairs; DE = 1+6*rho, rho 0.4-0.8 across USD pairs; sigma = 6h move of EURUSD (daily ATR ~70 pips); literature effect: 2014-19 dollar-portfolio 1.6-3.1%/yr = ~0.6-1.2 bp/day per window = 0.7-1.4 pips (full 1999-2019 sample ~2.5 bp = 2.7 pips -> delta 0.125)",
     "H1 stored for sample window (no new data); fix times need a London/Frankfurt/Tokyo clock (small calendar addition)", "LOW", "FREQUENCY-FEASIBLE; EFFECT/COST-INFEASIBLE (needs gross 2.7-5.1 pips vs 2.7 pips whole-sample and 0.7-1.4 pips 2014-19 documented)"),
    ("F2", "Local-trading-hours currency depreciation (EUR/GBP/CHF vs USD)", "H1", "LITERATURE-SUPPORTED (Breedon-Ranaldo 2013; Ranaldo 2009) - ALREADY SCREENED AS SS-1",
     (60, 60), (2.1, 2.1), (None, None), (1.0, 1.5), None,
     "Stage 1 measured: 59.7 accepted/month, DE 2.08, gross mean +0.002R, delta +0.0006R CI [-0.009,+0.010], MDE 0.013R", "stored H1", "LOW", "SCREENED - not re-proposed (no retest authorised)"),
    ("F3", "European-morning direction continues into New York hours", "H1", "SPECULATIVE; RUB-only analogue (Elaut-Froemmel-Lampaert 2018) - ALREADY SCREENED AS SS-2",
     (12, 12), (2.0, 2.0), (None, None), (1.0, 1.5), None,
     "Stage 1 measured: 12.2 accepted/month, DE 2.04, delta +0.003R CI [-0.021,+0.028]", "stored H1", "LOW", "SCREENED - not re-proposed"),
    ("F4", "Month-end equity-hedging flow before the 4pm London fix", "H1", "LITERATURE-SUPPORTED, mechanism only (Melvin-Prins, JFM 2015); effect size not verified by me",
     (3, 7), (3.5, 6.0), (20, 25), (1.0, 2.0), None,
     "one event per month per pair", "H1 stored", "LOW", "FREQUENCY-INFEASIBLE (~12 events/yr)"),
    ("F5", "Scheduled announcement surprises (NFP, CPI, FOMC, ECB)", "M1-M15 around release", "LITERATURE-SUPPORTED (Andersen-Bollerslev-Diebold-Vega, AER 2003) - price discovery within minutes",
     (20, 60), (2.0, 4.0), (20, 40), (2.0, 10.0), None,
     "~10-20 high-impact releases/month x affected pairs; release-time spread widening is an ASSUMPTION to be measured", "BLOCKED: point-in-time consensus/actual data and M1 history not available; not authorised to acquire", "HIGH", "DATA-BLOCKED; cost at release unknown"),
    ("F6", "Generic intraday trend-following / reversal rules", "M15-H4", "LITERATURE MIXED (Neely-Weller 2003: intraday, no excess return after costs; Hsu-Taylor-Wang 2016 abstract: substantial daily predictability, cost treatment unverified; Olson 2004 decline; Park-Irwin 2007 data-snooping)",
     (50, 300), (2.0, 4.0), (15, 40), (1.0, 2.0), None,
     "H1/H4 rule firing 0.3-1.5x per pair-day", "H1/H4 stored; M15 not stored for the sample window", "MEDIUM", "FREQUENCY-FEASIBLE; no strong prior either way at daily horizon, low prior intraday at retail cost; would need 0.13-0.23 sd net-of-cost-equivalent gross"),
    ("F7", "Round-number / stop-cluster reversals and accelerations", "M5-M15", "LITERATURE-SUPPORTED, DATED (Osler, J. Finance 2003: stop-loss/take-profit clustering at round numbers; sample years not verified by me)",
     (40, 200), (2.5, 5.0), (10, 30), (1.0, 2.0), None,
     "rule frequency depends on level grid; ASSUMPTION", "BLOCKED: M5/M15 history for the sample window not stored (pilot is in the excluded period)", "MEDIUM", "DATA-BLOCKED"),
    ("F8", "H1/H4 volatility expansion then continuation or reversal", "H1-H4", "SPECULATIVE (volatility clustering is robust; direction after expansion has no primary support found; Glattfelder-Dupuis-Olsen 2010 describe scaling laws, not tradable returns)",
     (30, 150), (2.5, 5.0), (20, 60), (1.0, 2.0), None,
     "expansion events 0.2-1 per pair-day; vol shocks are strongly common across USD pairs", "H1/H4 stored", "LOW-MEDIUM", "SPECULATIVE; screened analogues at daily horizon (VB-1/VB-2) not established"),
    ("F9", "Session-open range breakout (Asian range, London/NY open)", "H1 (M15 preferred)", "SPECULATIVE (no peer-reviewed support found; practitioner sources only)",
     (60, 147), (3.0, 5.0), (20, 50), (1.0, 2.0), None,
     "one setup per pair-day at most", "H1 stored", "LOW", "SPECULATIVE"),
    ("F10", "Short-horizon cross-currency lead-lag", "sub-minute", "LITERATURE MIXED/NEGATIVE for tradability (Basnarkov et al., Physica A 2020: most currency-pair lagged correlations insignificant)",
     (0, 0), (None, None), (None, None), (None, None), None,
     "one-minute effects; cross rates are deterministic functions of the USD legs, so they add no independent information", "BLOCKED: needs tick/M1 and low-latency execution", "HIGH", "INFEASIBLE at H1 / retail latency"),
    ("F11", "Cross-sectional currency momentum (monthly)", "monthly", "LITERATURE-SUPPORTED, partly cost-explained (Menkhoff-Sarno-Schmeling-Schrimpf, JFE 2012); not intraday",
     (1, 7), (1.2, 2.0), (None, None), (None, None), None,
     "monthly rebalance; 7 USD pairs; RS-1 (weekly analogue) measured 5.9 trades/month, 8-13 years to ESS 500", "stored H1/D1", "LOW", "FREQUENCY-INFEASIBLE"),
]


def fm(x, k=2):
    return "" if x is None else f"{x:.{k}f}"


out = []
for (i, d, tf, cl, tpm, de, sig, spr, lit, basis, data, ops, verdict) in ROWS:
    lo, hi = tpm
    ess_m = (lo / de[1], hi / de[0]) if de[0] and hi else (None, None)
    m500 = (500 * de[0] / hi if hi else None, 500 * de[1] / lo if lo else None)
    e80 = (ess_for_power(D_NET[1]), ess_for_power(D_NET[0]))          # ESS for 80% power at exactly PF 1.30, alpha 0.025: ~873-1018
    m800 = (m500[0] * e80[0] / 500 if m500[0] else None, m500[1] * e80[1] / 500 if m500[1] else None)
    dmin_lo = D_NET[0] + (spr[0] / sig[1] if sig[1] and spr[0] else 0) if sig[1] else None
    dmin_hi = D_NET[1] + (spr[1] / sig[0] if sig[0] and spr[1] else 0) if sig[0] else None
    h_ess = (lo * HIST_MONTHS / de[1], hi * HIST_MONTHS / de[0]) if de[0] and hi else (None, None)
    pw_lo = power(dmin_hi, h_ess[0]) if (dmin_hi and h_ess[0]) else None       # worst case: highest required effect, lowest ESS
    pw_hi = power(dmin_lo, h_ess[1]) if (dmin_lo and h_ess[1]) else None
    plit = (power(lit[0], h_ess[0]), power(lit[1], h_ess[1])) if lit and h_ess[0] else (None, None)
    pnet500 = power(D_NET[0], 500), power(D_NET[1], 500)
    out.append({
        "id": i, "direction": d, "timeframe": tf, "evidence_class": cl,
        "resolved_trades_per_month_lo": fm(lo, 0), "resolved_trades_per_month_hi": fm(hi, 0),
        "design_effect_lo": fm(de[0], 1), "design_effect_hi": fm(de[1], 1),
        "ess_per_month_lo": fm(ess_m[0], 1), "ess_per_month_hi": fm(ess_m[1], 1),
        "months_to_ess500_best": fm(m500[0], 1), "months_to_ess500_worst": fm(m500[1], 1),
        "months_to_80pct_power_at_PF1p30_best": fm(m800[0], 1), "months_to_80pct_power_at_PF1p30_worst": fm(m800[1], 1),
        "qualifies_within_12m_best_case": "" if m500[0] is None else str(m500[0] <= 12), "qualifies_within_24m_best_case": "" if m500[0] is None else str(m500[0] <= 24),
        "qualifies_within_24m_worst_case": "" if m500[1] is None else str(m500[1] <= 24),
        "sigma_trade_pips_lo": fm(sig[0], 0), "sigma_trade_pips_hi": fm(sig[1], 0), "full_spread_pips_lo": fm(spr[0], 1), "full_spread_pips_hi": fm(spr[1], 1),
        "min_net_effect_sd_for_PF1p30": f"{D_NET[0]:.3f}-{D_NET[1]:.3f}", "min_gross_effect_sd_lo": fm(dmin_lo, 3), "min_gross_effect_sd_hi": fm(dmin_hi, 3),
        "min_gross_effect_pips_lo": fm(dmin_lo * sig[0] if dmin_lo and sig[0] else None, 1), "min_gross_effect_pips_hi": fm(dmin_hi * sig[1] if dmin_hi and sig[1] else None, 1),
        "literature_effect_sd_lo": fm(lit[0], 3) if lit else "", "literature_effect_sd_hi": fm(lit[1], 3) if lit else "",
        "historical_ess_54m_lo": fm(h_ess[0], 0), "historical_ess_54m_hi": fm(h_ess[1], 0),
        "historical_power_at_min_gross_effect_worst": fm(pw_lo, 2), "historical_power_at_min_gross_effect_best": fm(pw_hi, 2),
        "historical_power_at_literature_effect_lo": fm(plit[0], 2), "historical_power_at_literature_effect_hi": fm(plit[1], 2),
        "power_at_PF1p30_net_effect_with_ESS500_alpha0p025": f"{pnet500[0]:.2f}-{pnet500[1]:.2f}",
        "data_requirement_and_availability": data, "operational_complexity": ops, "basis_and_assumptions": basis, "feasibility_verdict": verdict})

path = ROOT / "ALPHA_NEXT_GENERATION_FEASIBILITY_MATRIX.csv"
with open(path, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
print("net effect sd", [round(x, 4) for x in D_NET], "| ESS for 80% power at PF1.30 (alpha 0.05/0.025):", round(ess_for_power(D_NET[1], 0.8, 0.05)), round(ess_for_power(D_NET[0], 0.8, 0.05)),
      round(ess_for_power(D_NET[1], 0.8, 0.025)), round(ess_for_power(D_NET[0], 0.8, 0.025)), "| power at ESS 500 alpha .05:", round(power(D_NET[0], 500, .05), 2), round(power(D_NET[1], 500, .05), 2))
for r in out:
    print(r["id"], r["months_to_ess500_best"], r["months_to_ess500_worst"], "| gross min sd", r["min_gross_effect_sd_lo"], r["min_gross_effect_sd_hi"], "pips", r["min_gross_effect_pips_lo"], r["min_gross_effect_pips_hi"],
          "| hist ESS", r["historical_ess_54m_lo"], r["historical_ess_54m_hi"], "| pw@min", r["historical_power_at_min_gross_effect_worst"], r["historical_power_at_min_gross_effect_best"],
          "| pw@lit", r["historical_power_at_literature_effect_lo"], r["historical_power_at_literature_effect_hi"])
