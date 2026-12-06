"""Writes ALPHA_MULTI_ASSET_FEASIBILITY_MATRIX.csv (desk research + arithmetic; no data, no backtests).  Run from the repo root:
    .venv/bin/python alpha_phase0a/lab/tools/wp29_matrix.py
Evidence tags used in the text cells:  [V] checked this session against a bibliographic record/abstract/vendor page;  [S] search-snippet level only;
[B] background knowledge, NOT verified this session;  [A] assumption or estimate (ranges).  Costs and prices are indicative, change over time and must be re-checked."""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wp29_arithmetic import n_eff, years_for_power  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]

# id, asset class, behaviour/horizon, N markets (planning), rho (lo,hi), rebalances/yr, DE_time (lo,hi), net SR scenario (lo,hi) [A]
ROWS = [
 dict(id="EQ1", asset="Equity indices", behaviour="Time-series trend / momentum (monthly)", N=6, rho=(0.6, 0.8), reb=12, de=(1.5, 2.5), sr=(0.1, 0.4),
  evidence="Time-series momentum significant in equity-index futures among 58 instruments (Moskowitz-Ooi-Pedersen, JFE 2012) [V]; 10-month moving-average timing on US equities since 1900 (Faber, 2007) [S] with a data-snooping caveat for the chosen window [S]",
  net_cost="MOP/Faber are gross or lightly costed [S]; index futures/ETF costs are small relative to monthly moves [A]",
  cross="Many markets and decades (MOP); Faber out-of-sample on four other markets [S]", persistence="Trend-following funds weak in the 2010s: SG Trend Index Sharpe 0.05 in 2010-18 vs 0.28 since 2000 [S, AQR 2019 via secondary summary]",
  instruments="UCITS index ETFs (physical); index CFD/spread bet; micro index futures via a futures broker", itype="ETF / CFD / future",
  regulatory="US-listed ETFs not available to UK retail without a KID; UCITS ETFs are the route [V]. CFDs: leverage cap by underlying volatility (30:1 to 2:1), 50% margin close-out, negative-balance protection, mandatory loss-rate warning [V]; tier for indices not verified",
  costs="CFD: spread (FTSE 100 'from 1 point' on one IG page) [S]; overnight funding = benchmark rate + admin fee (IG UK example 3.4%) [S]. Futures: ES commission+exchange+regulatory about USD 2.25 per contract, micro exchange fee about USD 0.35 [S]; quarterly roll. ETF: ongoing charge roughly 0.1-0.25% [S]",
  data="Index/ETF daily free for personal research with licence limits [S]; futures history paid (Norgate: about 100 futures markets, history from ~1980, price evidence conflicting USD 270/yr vs USD 30/month) [S]; AQR publishes TSMOM factor returns [V]",
  capital="Low for ETFs; moderate for futures (margin) [A]", ops="Low (monthly)", verdict="Component of a diversified trend portfolio (MA1); not standalone", priority="via MA1"),
 dict(id="EQ2", asset="Equity indices (cross-country)", behaviour="Value and momentum across country indices (monthly)", N=10, rho=(0.5, 0.8), reb=12, de=(1.5, 2.5), sr=(0.1, 0.35),
  evidence="Value and momentum premia in eight markets/asset classes with a strong common factor structure (Asness-Moskowitz-Pedersen, JF 2013) [V]",
  net_cost="Not established in the abstract [V]; costs matter more for long-short implementation [A]", cross="Eight markets/asset classes [V]", persistence="Post-publication decay documented for US equity anomalies generally (McLean-Pontiff 2016, 97 predictors) [V]; not specific to country indices",
  instruments="Country UCITS ETFs (long-only); index CFDs (short possible)", itype="ETF / CFD", regulatory="As EQ1", costs="As EQ1; long-short doubles financing/spread drag [A]",
  data="Index levels free/low-cost; valuation data (CAPE, earnings) paid or academic [B]", capital="Low-moderate [A]", ops="Low-moderate", verdict="Research input to portfolio construction (Model C); not standalone", priority="via MA1/PC"),
 dict(id="EN1", asset="Energy commodities", behaviour="Trend plus term-structure carry (monthly)", N=5, rho=(0.4, 0.7), reb=12, de=(1.5, 2.5), sr=(0.1, 0.4),
  evidence="Collateralised commodity futures returned about 5%/yr over T-bills, comparable to US equities, 1959-2004, negatively correlated with stocks and bonds and positively with inflation (Gorton-Rouwenhorst, FAJ 2006) [V]; 13 of 56 momentum strategies profitable, contrarian ones not, returns related to backwardation/contango (Miffre-Rallis, JBF 2007) [V]; carry predicts returns in commodities (Koijen et al., JFE 2018) [V]",
  net_cost="Not established in abstracts [V]", cross="Many commodities, 45+ years (GR) [V]", persistence="Later update exists ('Ten Years Later') not read [V title only]",
  instruments="Commodity CFD on futures; micro/mini futures; commodity ETCs (roll and contango drag in the product)", itype="CFD / future / ETC",
  regulatory="Commodity CFD leverage cap lower than FX (tier not verified); futures need a futures-capable broker [A]", costs="CFD spreads: Brent 2.8 and natural gas 3 'points' on an IG UK charges page (labels unclear) [S]; futures carry no overnight funding but wider spreads [S]; contango/backwardation embedded in rolls [V mechanism]",
  data="Continuous contracts need paid futures data or a vendor (Norgate, Databento: from USD 0.50/GB per vendor page, ~USD 2/GB per third party; historical licence terms unclear) [S]", capital="Moderate [A]", ops="Moderate (rolls, contract specifications)", verdict="Possible diversifier inside MA1; weak standalone retail case", priority="via MA1"),
 dict(id="PM1", asset="Precious metals", behaviour="Trend (gold/silver) and hedge role", N=2, rho=(0.6, 0.8), reb=12, de=(1.5, 2.5), sr=(0.0, 0.3),
  evidence="Gold is an unreliable inflation and currency hedge over practical horizons; real price mean-reverts (Erb-Harvey, FAJ 2013) [V]; metals included in commodity trend evidence [V]",
  net_cost="Not established [V]", cross="Few instruments; strongly correlated [A]", persistence="n/a", instruments="Spot gold/silver CFD; physically backed ETC/ETF; futures", itype="CFD / ETC / future",
  regulatory="Gold CFD leverage tier not verified here [B]", costs="Spot silver 2 'points' on an IG UK charges page (label unclear) [S]; funding on CFDs as EQ1", data="Spot series free to low-cost [A]; futures paid", capital="Low [A]", ops="Low",
  verdict="Allocation question (Model C), not a signal research programme", priority="no"),
 dict(id="AG1", asset="Agricultural commodities", behaviour="Trend / carry / hedging pressure", N=6, rho=(0.15, 0.35), reb=12, de=(1.5, 2.5), sr=(0.1, 0.35),
  evidence="Included in commodity futures evidence above (Gorton-Rouwenhorst; Miffre-Rallis) [V]; no agriculture-specific primary source reviewed",
  net_cost="Not established [V]", cross="Several markets, moderately correlated [A]", persistence="Not reviewed", instruments="Limited retail CFDs (wide spreads) [B]; futures; ETCs", itype="CFD / future / ETC",
  regulatory="As EN1", costs="Spreads on agricultural CFDs not verified; likely wide relative to move [A]", data="Futures history paid; seasonal/fundamental data additional [A]", capital="Moderate [A]", ops="Moderate-high (seasonality, contract months)",
  verdict="Low priority: thin retail instruments, no specific evidence reviewed", priority="no"),
 dict(id="GB1", asset="Government bonds / rates", behaviour="Trend and carry (monthly)", N=5, rho=(0.4, 0.7), reb=12, de=(1.5, 2.5), sr=(0.1, 0.4),
  evidence="Time-series momentum in developed government-bond futures (MOP 2012) [V]; carry predicts returns in global bonds and US Treasuries (Koijen et al. 2018) [V]; 10-month SMA on 10-year Treasuries since 1973 (Faber) [S]",
  net_cost="Not established in abstracts [V]", cross="Several countries, decades [V]", persistence="Not reviewed", instruments="Gilts held directly; UCITS bond ETFs (e.g. hedged global aggregate, ongoing charge about 0.08% for one Vanguard fund) [S]; bond CFDs (FCA 30:1 vs ESMA 5:1 for certain government-bond CFDs) [V]; bond futures",
  itype="Security / ETF / CFD / future", regulatory="PRIIPs/KID limits on US ETFs [V]; CFD rules as above [V]", costs="ETF ongoing charge low; bond CFD spreads and funding not verified; roll for futures [A]",
  data="Yield curves free (central banks, FRED) [B]; futures history paid", capital="Low-moderate [A]", ops="Low-moderate", verdict="Useful diversifier in MA1 and in the passive benchmark; standalone signal research not recommended", priority="via MA1"),
 dict(id="SE1", asset="Liquid individual equities", behaviour="Cross-sectional momentum / value / quality (monthly)", N=100, rho=(0.2, 0.4), reb=12, de=(1.5, 3.0), sr=(0.1, 0.3),
  evidence="Anomalies decay after publication (McLean-Pontiff 2016) [V]; roughly halved since decimalisation, link to arbitrage activity, later challenged (Chordia et al. 2014; Auer-Rottmann 2019) [V]; most anomalies with <50% monthly turnover keep significant net spreads if cost-managed, few high-turnover ones do (Novy-Marx-Velikov 2016) [V]; a new factor needs t > 3.0 (Harvey-Liu-Zhu 2016) [V]",
  net_cost="Yes for US stocks: Lesmond-Schill-Zhou argue momentum profits are largely illusory after costs (1980-98) [V]; Novy-Marx-Velikov [V]", cross="Large cross-section, many decades (US-centric) [V]", persistence="Decay documented [V]",
  instruments="Directly held shares (ISA/SIPP wrappers) [B]; share CFDs (leverage cap lower); UCITS factor ETFs", itype="Security / CFD / ETF", regulatory="Short selling only via CFD (borrow cost) [B]; UK stamp duty on purchases [B]; CFD rules [V]",
  costs="Spread + commission + stamp duty (UK purchases) [B]; CFD financing [S]; impact for small caps [B]", data="Survivorship-bias-free equity histories are paid (delistings) [B]; free vendors are personal-use [S]", capital="Moderate-high for diversification (many names) [A]", ops="Moderate-high",
  verdict="Weaker net-of-cost, decaying evidence; factor ETFs are the only low-friction retail form", priority="no (maybe as ETF tilt in PC)"),
 dict(id="SE2", asset="Liquid individual equities", behaviour="Short-term reversal / post-earnings drift (daily-weekly)", N=100, rho=(0.2, 0.4), reb=52, de=(2.0, 4.0), sr=(0.0, 0.3),
  evidence="High-turnover anomalies mostly do not survive costs (Novy-Marx-Velikov 2016) [V]; same decay evidence as SE1 [V]", net_cost="Mostly negative [V]", cross="US-centric", persistence="Decay [V]",
  instruments="Share CFDs / spread bets", itype="CFD", regulatory="CFD rules [V]", costs="Spread+financing on frequent turnover [A]", data="Intraday/earnings-event data paid [B]", capital="Moderate", ops="High", verdict="Reject on cost evidence", priority="no"),
 dict(id="MA1", asset="Diversified multi-asset", behaviour="Time-series trend across equity, bond, currency and commodity markets (monthly, volatility-scaled)", N=60, rho=(0.10, 0.25), reb=12, de=(1.5, 2.5), sr=(0.05, 0.4),
  evidence="Significant time-series momentum in every one of 58 liquid futures; diversified portfolio earns substantial abnormal returns with little factor exposure, best in extreme markets (MOP 2012) [V]; profitable from 1880 across 67 markets of four asset classes (Hurst-Ooi-Pedersen, JPM 2017, per the publisher page) [V]",
  net_cost="Baltas-Kosowski: improved volatility estimators and trend detection cut turnover by more than one third, results robust to transaction costs [S]; no capacity constraints found for trend-following funds [S]. But CTA net-of-fee excess returns over T-bills were insignificantly different from zero in 1994-2012 while gross excess returns were 6.1% (Bhardwaj-Gorton-Rouwenhorst, RFS 2014) [V]",
  cross="Many markets and a century [V]", persistence="Weak decade: SG Trend Index Sharpe 0.05 in 2010-18 vs 0.28 since 2000; Barclay CTA Index since March 2009 Sharpe about 0.1 +/- 0.3 s.e. [S, secondary]",
  instruments="Mix of UCITS ETFs (equity, bond, gold), commodity ETCs, CFDs and micro futures", itype="ETF / CFD / future",
  regulatory="CFD retail restrictions and loss-rate disclosure (about 80% of retail CFD accounts lose money per FCA statements) [V]; ETF route avoids leverage and funding", costs="Monthly turnover; per-trade cost small vs monthly move; leverage and funding if CFD [S]",
  data="AQR monthly TSMOM factor returns free [V]; ETF/index series free to low-cost; futures history paid (see EN1)", capital="Moderate for futures diversification; low for ETF implementation [A]", ops="Moderate", verdict="Best-supported direction; portfolio-level qualification only", priority="1"),
 dict(id="FX1", asset="Foreign exchange (control)", behaviour="Seven USD pairs, H1/H4 rules (Stage 1 and WP25-28)", N=7, rho=(0.3, 0.7), reb=252, de=(3.0, 6.0), sr=(0.0, 0.3),
  evidence="Our eight hypotheses: none established; fix-time effect is a dealer liquidity premium and the demander's cost-adjusted return is significantly negative (Krohn et al. 2024) [V]; daily FX rules: substantial predictability in Hsu-Taylor-Wang abstract, cost treatment unverified [V]; intraday rules: no excess return after costs (Neely-Weller 2003) [V]",
  net_cost="Negative for liquidity demanders (Krohn et al.) [V]", cross="Seven correlated USD pairs", persistence="Stage 1 sample 2021-26: not established", instruments="Spot FX CFD/spread bet", itype="CFD",
  regulatory="FX CFD leverage 30:1 for majors [V partially]; negative-balance protection [V]", costs="Assumed 1-2 pip spreads [A]; financing/rollover on CFDs [S]", data="Held (H1/H4); sub-hourly not held for the sample window", capital="Low", ops="Low (existing)", verdict="Comparison control: closed", priority="closed"),
 dict(id="PB0", asset="Passive benchmark", behaviour="Global equity UCITS ETF + hedged global aggregate bond UCITS ETF, rebalanced annually (e.g. 60/40 or 80/20)", N=2, rho=(0.0, 0.3), reb=1, de=(1.0, 1.0), sr=(0.2, 0.5),
  evidence="Control, not a hypothesis. Candidate funds exist (e.g. Vanguard FTSE All-World UCITS ETF ongoing charge quoted 0.22% on one site and 0.14% on another [S, conflicting]; Vanguard Global Aggregate Bond UCITS ETF GBP hedged 0.08% [S])",
  net_cost="Cost = ongoing charge + spread + any platform fee [A]", cross="n/a", persistence="n/a", instruments="UCITS ETFs in ISA/SIPP or GIA [B]", itype="ETF", regulatory="Low", costs="About 0.1-0.25% a year plus platform costs [S/A]",
  data="Index/ETF history free to low-cost", capital="None specific", ops="Very low", verdict="Mandatory yardstick for any active claim", priority="control"),
]


def fmt(x, k=1):
    return f"{x:.{k}f}"


out = []
for r in ROWS:
    ne_lo, ne_hi = n_eff(r["N"], r["rho"][1]), n_eff(r["N"], r["rho"][0])
    dec = (r["N"] * r["reb"],)
    y_lo = 500 * r["de"][0] / (r["reb"] * ne_hi) if r["reb"] * ne_hi else None            # best case years to ESS 500 if each effective bet per rebalance is one observation
    y_hi = 500 * r["de"][1] / (r["reb"] * ne_lo)
    sr_lo, sr_hi = r["sr"]
    p_hi = years_for_power(sr_hi, two_sided=False) if sr_hi > 0 else float("inf")
    p_lo = years_for_power(sr_lo, two_sided=False) if sr_lo > 0 else float("inf")
    out.append({
        "id": r["id"], "asset_class": r["asset"], "behaviour_and_horizon": r["behaviour"], "published_evidence_with_verification_tags": r["evidence"],
        "evidence_after_transaction_costs": r["net_cost"], "evidence_across_markets_and_periods": r["cross"], "persistence_and_decay_evidence": r["persistence"],
        "uk_retail_instruments": r["instruments"], "instrument_type": r["itype"], "regulatory_and_execution_constraints": r["regulatory"], "indicative_costs_spreads_financing_rolls": r["costs"],
        "data_availability_licence_indicative_cost": r["data"], "markets_N_planning": r["N"], "assumed_pairwise_correlation_lo": r["rho"][0], "assumed_pairwise_correlation_hi": r["rho"][1],
        "effective_independent_bets_lo": fmt(ne_lo, 2), "effective_independent_bets_hi": fmt(ne_hi, 2), "structural_decisions_per_year": r["N"] * r["reb"], "design_effect_time_lo": r["de"][0], "design_effect_time_hi": r["de"][1],
        "trade_count_years_to_ESS500_best": fmt(y_lo), "trade_count_years_to_ESS500_worst": fmt(y_hi),
        "assumed_net_sharpe_lo": sr_lo, "assumed_net_sharpe_hi": sr_hi,
        "years_for_80pct_power_at_net_sharpe_hi": "n/a" if not math.isfinite(p_hi) else fmt(p_hi), "years_for_80pct_power_at_net_sharpe_lo": "n/a (no power)" if not math.isfinite(p_lo) else fmt(p_lo),
        "capital_requirement": r["capital"], "operational_complexity": r["ops"], "assessment": r["verdict"], "priority": r["priority"]})

for o in out:
    if o["id"] == "FX1":
        o["trade_count_years_to_ESS500_best"] = o["trade_count_years_to_ESS500_worst"] = "see ALPHA_NEXT_GENERATION_FEASIBILITY_MATRIX.csv (intraday trade counts)"
    if o["id"] == "PB0":
        o["trade_count_years_to_ESS500_best"] = o["trade_count_years_to_ESS500_worst"] = "n/a (benchmark)"
with open(ROOT / "ALPHA_MULTI_ASSET_FEASIBILITY_MATRIX.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
for o in out:
    print(o["id"], "Neff", o["effective_independent_bets_lo"], o["effective_independent_bets_hi"], "| yrs ESS500", o["trade_count_years_to_ESS500_best"], o["trade_count_years_to_ESS500_worst"],
          "| yrs 80% power at SR hi/lo", o["years_for_80pct_power_at_net_sharpe_hi"], o["years_for_80pct_power_at_net_sharpe_lo"])
