"""Writes ALPHA_MULTI_ASSET_FEASIBILITY_MATRIX.csv (desk research + arithmetic; no data, no backtests).  Run from the repo root:
    .venv/bin/python alpha_phase0a/lab/tools/wp29_matrix.py
Evidence tags used in the text cells:  [V] checked this session against a bibliographic record/abstract/vendor page;  [S] search-snippet level only;
[FT] full text retrieved this session and targeted passages read (not necessarily cover to cover);  [B] background knowledge, NOT verified this session;  [A] assumption or estimate (ranges);  [I] my interpretation.  Costs and prices are indicative, change over time and must be re-checked."""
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
  evidence="Anomalies decay after publication (McLean-Pontiff 2016) [V]; roughly halved since decimalisation, link to arbitrage activity, later challenged (Chordia et al. 2014; Auer-Rottmann 2019) [V]; most anomalies with <50% monthly turnover keep significant net spreads if cost-managed, few high-turnover ones do (Novy-Marx-Velikov 2016) [V]; a new factor needs t > 3.0 (Harvey-Liu-Zhu 2016) [V]; 447 anomalies replicated with microcaps alleviated and value weighting: 64% insignificant at 5% and 85% at t>=3 (Hou-Xue-Zhang, RFS 2020, NBER WP) [FT]; the opposite conclusion: 98% of 161 clearly significant predictors replicate at t>1.96 and decay after publication stays partial (Chen-Zimmermann, CFR 2022, FEDS WP) [FT]; the two differ mainly in universe weighting/microcaps and in which predictors count as claimed [I]; across 241 anomalies in 39 markets the US is the only country with a reliable post-publication decline (Jacobs-Muller, JFE 2020, abstract via search) [S]",
  net_cost="Yes for US stocks: Lesmond-Schill-Zhou argue momentum profits are largely illusory after costs (1980-98) [V]; Novy-Marx-Velikov [V]", cross="Large cross-section, many decades (US-centric) [V]", persistence="Decay documented [V]",
  instruments="Directly held shares (ISA/SIPP wrappers) [B]; share CFDs (leverage cap lower); UCITS factor ETFs", itype="Security / CFD / ETF", regulatory="Short selling only via CFD (borrow cost) [B]; UK stamp duty on purchases [B]; CFD rules [V]",
  costs="Spread + commission + stamp duty (UK purchases) [B]; CFD financing [S]; impact for small caps [B]", data="Survivorship-bias-free equity histories are paid (delistings) [B]; free vendors are personal-use [S]", capital="Moderate-high for diversification (many names) [A]", ops="Moderate-high",
  verdict="Weaker net-of-cost, decaying evidence; factor ETFs are the only low-friction retail form", priority="no (maybe as ETF tilt in PC)"),
 dict(id="SE2", asset="Liquid individual equities", behaviour="Short-term reversal / post-earnings drift (daily-weekly)", N=100, rho=(0.2, 0.4), reb=52, de=(2.0, 4.0), sr=(0.0, 0.3),
  evidence="High-turnover anomalies mostly do not survive costs (Novy-Marx-Velikov 2016) [V]; same decay evidence as SE1 [V]", net_cost="Mostly negative [V]", cross="US-centric", persistence="Decay [V]",
  instruments="Share CFDs / spread bets", itype="CFD", regulatory="CFD rules [V]", costs="Spread+financing on frequent turnover [A]", data="Intraday/earnings-event data paid [B]", capital="Moderate", ops="High", verdict="Reject on cost evidence", priority="no"),
 dict(id="MA1", asset="Diversified multi-asset", behaviour="Time-series trend across equity, bond, currency and commodity markets (monthly, volatility-scaled)", N=60, rho=(0.10, 0.25), reb=12, de=(1.5, 2.5), sr=(0.05, 0.4),
  evidence="Significant time-series momentum in every one of 58 liquid futures; diversified portfolio earns substantial abnormal returns with little factor exposure, best in extreme markets (MOP 2012) [V]; profitable from 1880 across 67 markets of four asset classes (Hurst-Ooi-Pedersen, JPM 2017, per the publisher page) [V]; 2014 AQR update read in full: Jan 1880-Dec 2013 simulated gross 14.9%, net of 2/20 fees 11.2%, volatility 9.7%, net Sharpe 0.77, correlation to S&P 500 0.00; 2000-13 net Sharpe 0.62; hypothetical, simulated costs [FT]; Lemperiere et al. (CFM, 2014 arXiv): t-stat about 5 since 1960 and about 10 since 1800 after removing drift, four asset classes [FT]; authors of MOP, HOP and Lemperiere et al. are managers of trend-following products [I]; contrary: asset-by-asset regressions show little evidence of TSM, the pooled t-stat is below bootstrap critical values, and a strategy using the historical sample mean performs about the same (Huang-Li-Wang-Zhou, JFE 2020, abstract via search) [S]",
  net_cost="Baltas-Kosowski: improved volatility estimators and trend detection cut turnover by more than one third, results robust to transaction costs [S]; no capacity constraints found for trend-following funds [S]. But CTA net-of-fee excess returns over T-bills were insignificantly different from zero in 1994-2012 while gross excess returns were 6.1% (Bhardwaj-Gorton-Rouwenhorst, RFS 2014) [V]",
  cross="Many markets and a century [V]", persistence="Weak decade: SG Trend Index Sharpe 0.05 in 2010-18 vs 0.28 since 2000; Barclay CTA Index since March 2009 Sharpe about 0.1 +/- 0.3 s.e. [S, secondary]",
  instruments="Mix of UCITS ETFs (equity, bond, gold), commodity ETCs, CFDs and micro futures", itype="ETF / CFD / future",
  regulatory="CFD retail restrictions and loss-rate disclosure (about 80% of retail CFD accounts lose money per FCA statements) [V]; ETF route avoids leverage and funding", costs="Monthly turnover; per-trade cost small vs monthly move; leverage and funding if CFD [S]",
  data="AQR monthly TSMOM factor returns free [V]; ETF/index series free to low-cost; futures history paid (see EN1)", capital="Moderate for futures diversification; low for ETF implementation [A]", ops="Moderate", verdict="Best-supported direction; portfolio-level qualification only", priority="1"),
 dict(id="FX2", asset="Foreign exchange (non-intraday)", behaviour="Carry and cross-sectional currency momentum across G10 (monthly)", N=9, rho=(0.3, 0.7), reb=12, de=(1.5, 2.5), sr=(0.1, 0.4),
  evidence="Currency momentum: excess returns of about 6-10% a year for short holding periods, Sharpe ratios up to about 0.95 for 1-month formation and holding, gross; not explained by risk factors; partly explained by transaction costs (Menkhoff-Sarno-Schmeling-Schrimpf, JFE 2012) [FT]; G10 carry: dollar-neutral carry shows insignificant abnormal returns while the dollar-exposure part earns significant abnormal returns; equity, bond, FX, volatility and downside risk do not explain profitability (Daniel-Hodrick-Lu, NBER WP 2014) [FT abstract-level]; Burnside-Eichenbaum-Rebelo (2011) review three explanations: risk, peso events, price pressure [FT abstract-level]",
  net_cost="Menkhoff et al.: bid-ask adjustment lowers momentum profitability because portfolios tilt to high-cost currencies; transaction costs do not fully explain it [FT; BIS WP abstract via search]", cross="Up to 48 currencies, 1976-2010 in Menkhoff et al. [S]; G10 in Daniel et al. [FT]", persistence="Post-2010 behaviour not reviewed; carry known for crash risk [B]",
  instruments="Spot FX CFD held overnight (carry earned or paid through financing); forwards via institutional route [B]", itype="CFD",
  regulatory="FX CFD rules as FX1 [V partially]; overnight financing replaces the interest differential, which is the carry itself [I]", costs="Retail CFD financing includes an admin spread over benchmark [S]; whether financing erodes carry is not tested here [A]",
  data="Daily/monthly FX history free to low-cost; only seven USD pairs held in our store, crosses and forward points not held", capital="Low", ops="Low-moderate", verdict="Genuine multi-decade evidence, gross; retail CFD financing vs carry is the decisive unknown; a desk-test of financing arithmetic is possible", priority="2 (watch/feasibility)"),
 dict(id="CR1", asset="Cryptocurrency", behaviour="Cross-sectional factors (market, size, momentum) and Bitcoin attention/momentum (weekly)", N=20, rho=(0.6, 0.85), reb=52, de=(2.0, 4.0), sr=(0.0, 0.5),
  evidence="Bitcoin, Ripple, Ethereum 2011-2018: momentum over 1-4 week horizons; top weekly-return quintile Sharpe 0.45 vs bottom 0.19 at the 1-week horizon; attention (Google search, Twitter) predicts returns (Liu-Tsyvinski, RFS 2021, NBER WP) [FT]; 1,707 coins, 2014-2018: market, size and momentum capture cross-sectional returns; nine long-short strategies earn significant excess returns, all explained by the three-factor model (Liu-Tsyvinski-Wu, JF 2022, NBER WP) [FT]",
  net_cost="Not established in the passages read; no net-of-cost, shorting or capacity treatment found [FT partial]", cross="One boom-bust cycle; five-year coin panel; Bitcoin from 2011 [FT]", persistence="Post-2018 persistence not reviewed",
  instruments="UK retail: crypto derivatives (CFDs, futures) remain banned for retail; the FCA lifted the retail ban on crypto ETNs on 8 October 2025 for ETNs listed on UK recognised investment exchanges, with appropriateness tests and risk warnings [S]; spot via crypto exchanges is outside the existing venue [B]", itype="ETN / spot",
  regulatory="Retail crypto-derivative ban continues [S]; tax and custody not assessed [A]", costs="Exchange spreads and fees, ETN charges, borrow for shorts: not verified [A]", data="Exchange and aggregator price histories free to low-cost; survivorship (dead coins) and licence terms unverified [B]", capital="Low", ops="Moderate-high (custody, exchange risk)",
  verdict="Large gross anomalies on a short single-cycle sample; retail route limited to major-coin ETNs; evidence of net value not established", priority="watch (Stage 2-3)"),
 dict(id="VO1", asset="Equity index volatility (options)", behaviour="Variance risk premium via option selling / covered calls (monthly)", N=2, rho=(0.8, 0.95), reb=12, de=(1.5, 2.5), sr=(0.0, 0.3),
  evidence="1 Jul 1986-31 Dec 2013: CBOE BXM excess return 4.4%, volatility 13.4%, Sharpe 0.33, worst drawdown -43.0% versus S&P 500 5.4%, 18.5%, 0.29, -61.7% (Israelov-Nielsen, FAJ 2014) [FT]; the authors treat a covered call as long equity plus short volatility, earning the equity and volatility risk premia [FT]; Sharpe difference 0.04 has no stated standard error [I]",
  net_cost="Index-level figures; implementation costs not extracted [FT partial]", cross="One index, 27 years [FT]", persistence="Not reviewed", instruments="Exchange-traded index options through an options-capable UK broker; covered-call UCITS ETFs [B]", itype="Option / ETF",
  regulatory="Appropriateness assessments for options [B]; short-option tail losses are unbounded [B]", costs="Option spreads and commissions not verified [A]", data="Option histories paid [B]", capital="Moderate", ops="Moderate",
  verdict="A risk-transformation product with negative skew, not a demonstrated alpha; deferred", priority="watch"),
 dict(id="VO2", asset="Equity index volatility (VIX products)", behaviour="Long or short VIX exchange-traded products (daily-monthly)", N=1, rho=(0.0, 0.0), reb=12, de=(1.5, 2.5), sr=(-0.5, 0.0),
  evidence="VIX Short Term Total Return Futures Index fell more than 93% since inception with CAGR -34.8%, the futures curve sloping upward about 80% of the time (secondary summary of Whaley 2013) [S]; VIX ETPs have negative economic value in stock-bond portfolios for investors who cannot short sell, mixed otherwise (Christensen-Christiansen-Posselt, CREATES 2019 WP) [FT abstract-level]",
  net_cost="Negative for long exposure through roll cost and fees [S][FT abstract-level]", cross="US products since about 2009 [S]", persistence="n/a", instruments="UK/EU listed volatility ETPs [B]; US-listed products generally unavailable to UK retail without a KID [V by analogy]", itype="ETP",
  regulatory="Leveraged/inverse ETPs carry additional retail restrictions [B]", costs="Roll yield and product fees [S]", data="VIX futures history paid [B]", capital="Low", ops="Low", verdict="Reject long exposure on cost evidence; short exposure has tail risk; preserve as unsupported", priority="no"),
 dict(id="XA1", asset="Cross-asset allocation", behaviour="Portfolio construction and tactical trend filter on five asset classes (monthly)", N=5, rho=(0.1, 0.5), reb=12, de=(1.5, 2.5), sr=(0.0, 0.3),
  evidence="No portfolio-optimisation model among 14 evaluated across 7 datasets consistently beat the 1/N rule out of sample (DeMiguel-Garlappi-Uppal, RFS 2009, abstract via search) [S]; Faber: 10-month moving-average rule on five asset classes (US stocks, foreign stocks, bonds, real estate, commodities) at equal weights, long or cash, reported by the author to give equity-like returns with bond-like volatility and drawdowns, data 1973-2012 [FT abstract-level; single-author, non-journal-refereed working paper version read]",
  net_cost="Faber's costs treatment not extracted; monthly turnover is low [A]", cross="Five asset classes and US equities back to 1900 [FT abstract-level]", persistence="Updated by the author to 2012/2013; later periods not reviewed", instruments="UCITS ETFs in tax wrappers [B]", itype="ETF",
  regulatory="Low", costs="ETF charges, spreads, platform fees; tax on switching outside wrappers [B]", data="Index/ETF history free to low-cost; pre-ETF proxies from academic/index sources [B]", capital="Low", ops="Low",
  verdict="Lowest-friction active candidate; judged at portfolio level against the passive benchmark (R1)", priority="1 (gate)"),
 dict(id="MS1", asset="Equity index (intraday)", behaviour="Intraday momentum: first half-hour predicts last half-hour (daily)", N=3, rho=(0.7, 0.95), reb=252, de=(1.5, 3.0), sr=(0.2, 0.8),
  evidence="S&P 500 ETF 1993-2013: predictive R-squared 1.6%; sign-timing strategy 6.67% a year, volatility 6.19%, Sharpe 1.08 versus buy-and-hold 0.29, gross of retail costs (Gao-Han-Li-Zhou, JFE 2018) [FT]; over 60 futures 1974-2020 the effect appears across equities, bonds, commodities, currencies and is linked to gamma hedging by option market makers and leveraged ETFs (Baltussen-Da-Lammers-Martens, JFE 2021) [FT]",
  net_cost="Gao et al. state the effect remains significant after transaction costs; magnitude not extracted [FT statement]", cross="11 ETFs; 60+ futures [FT]", persistence="Post-sample persistence not reviewed", instruments="Index CFD / spread bet; index ETF", itype="CFD / ETF",
  regulatory="CFD rules [V]", costs="Index CFD spread and one financing day: not tested for this rule [A]", data="Intraday index/ETF data paid for long histories [B]", capital="Low", ops="Moderate (daily timing)",
  verdict="Documented, multi-asset, mechanism-based; retail-cost viability and recent persistence unverified; desk-test possible without data", priority="2 (watch/feasibility)"),
 dict(id="AN1", asset="Equity index (announcements)", behaviour="Pre-FOMC announcement drift (8 events a year)", N=1, rho=(0.0, 0.0), reb=8, de=(1.0, 1.5), sr=(0.0, 0.3),
  evidence="S&P 500 averaged +49 bp in the 24 hours before scheduled FOMC announcements since 1994, about 80% of annual realised excess returns (Lucca-Moench, JF 2015, NY Fed staff report) [FT]; drift essentially disappeared after about 2015 (Kurov-Wolfe-Gilbert, FRL 2021) and persisted only on press-conference days in a 2018 update [S]",
  net_cost="Not established", cross="US only in sources read", persistence="Deteriorated or disappeared on some definitions [S]", instruments="Index CFD / ETF", itype="CFD / ETF", regulatory="CFD rules [V]", costs="One round trip per event [A]", data="Index data and FOMC calendar free [A]", capital="Low", ops="Low",
  verdict="Documented then decayed; 8 events a year makes statistical qualification impossible; preserve as decayed", priority="no"),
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
        "data_availability_licence_indicative_cost": r["data"], "markets_N_planning": r["N"], "SCENARIO_assumed_pairwise_correlation_lo": r["rho"][0], "SCENARIO_assumed_pairwise_correlation_hi": r["rho"][1],
        "SCENARIO_effective_independent_bets_lo": fmt(ne_lo, 2), "SCENARIO_effective_independent_bets_hi": fmt(ne_hi, 2), "structural_decisions_per_year": r["N"] * r["reb"], "SCENARIO_design_effect_time_lo": r["de"][0], "SCENARIO_design_effect_time_hi": r["de"][1],
        "SCENARIO_trade_count_years_to_ESS500_best": fmt(y_lo), "SCENARIO_trade_count_years_to_ESS500_worst": fmt(y_hi),
        "SCENARIO_assumed_net_sharpe_lo": sr_lo, "SCENARIO_assumed_net_sharpe_hi": sr_hi,
        "ABSOLUTE_SHARPE_years_80pct_power_at_sharpe_hi": "n/a" if not math.isfinite(p_hi) else fmt(p_hi), "ABSOLUTE_SHARPE_years_80pct_power_at_sharpe_lo": "n/a (no power)" if not math.isfinite(p_lo) else fmt(p_lo),
        "capital_requirement": r["capital"], "operational_complexity": r["ops"], "assessment": r["verdict"], "priority": r["priority"]})

for o in out:
    if o["id"] == "FX1":
        o["SCENARIO_trade_count_years_to_ESS500_best"] = o["SCENARIO_trade_count_years_to_ESS500_worst"] = "see ALPHA_NEXT_GENERATION_FEASIBILITY_MATRIX.csv (intraday trade counts)"
    if o["id"] == "PB0":
        o["SCENARIO_trade_count_years_to_ESS500_best"] = o["SCENARIO_trade_count_years_to_ESS500_worst"] = "n/a (benchmark)"

# --- WP34 amendment (management D2/requirements 2 and 3): three different statistical questions are kept in separate columns.
#   ABSOLUTE_SHARPE_*      : years for 80% power that a strategy's own Sharpe ratio exceeds zero (one-sided 5%), at the scenario Sharpe.
#   BENCHMARK_RELATIVE_*   : years for 80% power that an overlay beats a named benchmark, using an INFORMATION RATIO (active return / tracking error) scenario.
#                            It is NOT the Sharpe ratio, and a Sharpe difference between two correlated portfolios is a third quantity (portfolio_lab.power).
# Every correlation, design effect, Sharpe and IR value is a scenario assumption [A], not an estimate from data.
REL = {"EQ1": ("passive buy-and-hold of the same index", 0.10, 0.30, "4-8% [A]"), "EQ2": ("passive country-index blend", 0.05, 0.25, "3-6% [A]")}
for o in out:
    rel = REL.get(o["id"])
    if rel:
        o["test_type_primary"] = "benchmark-relative information ratio (overlay or tilt vs " + rel[0] + ")"
        o["SCENARIO_information_ratio_lo"], o["SCENARIO_information_ratio_hi"], o["SCENARIO_tracking_error_range"] = rel[1], rel[2], rel[3]
        o["BENCHMARK_RELATIVE_years_80pct_power_at_IR_hi"] = fmt(years_for_power(rel[2]))
        o["BENCHMARK_RELATIVE_years_80pct_power_at_IR_lo"] = fmt(years_for_power(rel[1]))
    else:
        o["test_type_primary"] = "absolute Sharpe ratio vs zero (no benchmark-relative test defined for this row)" if o["id"] != "PB0" else "n/a (benchmark)"
        for k in ("SCENARIO_information_ratio_lo", "SCENARIO_information_ratio_hi", "SCENARIO_tracking_error_range", "BENCHMARK_RELATIVE_years_80pct_power_at_IR_hi", "BENCHMARK_RELATIVE_years_80pct_power_at_IR_lo"):
            o[k] = ""
with open(ROOT / "ALPHA_MULTI_ASSET_FEASIBILITY_MATRIX.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
for o in out:
    print(o["id"], "Neff", o["SCENARIO_effective_independent_bets_lo"], o["SCENARIO_effective_independent_bets_hi"], "| yrs ESS500", o["SCENARIO_trade_count_years_to_ESS500_best"], o["SCENARIO_trade_count_years_to_ESS500_worst"],
          "| yrs 80% power at SR hi/lo", o["ABSOLUTE_SHARPE_years_80pct_power_at_sharpe_hi"], o["ABSOLUTE_SHARPE_years_80pct_power_at_sharpe_lo"])
