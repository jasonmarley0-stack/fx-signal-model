"""Writes ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv (WP31): the permanent, expandable register of financial opportunities.
Desk research only: no market data, no backtests. Run from the repo root:
    .venv/bin/python alpha_phase0a/lab/tools/wp31_register.py

The register PRESERVES unsupported, decayed, rejected and unverified entries next to promising ones. Rows are only ever added or re-graded, never deleted.
Grades and vocabularies are defined in SIGNAL_IQ_GLOBAL_RESEARCH_UNIVERSE.md section 2 and ALPHA_PRIORITISED_RESEARCH_ROADMAP.md section 1.
Basis tags: FT full text read (targeted passages), FT-a full text abstract/intro only, AB abstract/record, S secondary, B background (NOT verified), A assumption.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

COLS = ["id", "area", "opportunity", "markets_instruments", "mechanism", "evidence_grade", "evidence_basis", "economic_rationale", "commercial_value",
        "data_availability", "statistical_feasibility", "transaction_costs", "execution_requirements", "risk_characteristics", "research_complexity", "scalability",
        "uk_retail_route", "persistence", "status", "roadmap_stage_reached", "next_step", "library_refs"]

R = []


def add(*v):
    assert len(v) == len(COLS), (v[0], len(v), len(COLS))
    R.append(dict(zip(COLS, v)))


# ---- Trend / momentum -------------------------------------------------------------------------------------------------------------------------------
add("R01", "Trend", "Multi-asset time-series trend (monthly, volatility-scaled)", "20-60 futures across equity indices, bonds, currencies, commodities",
    "Under- then over-reaction; risk transfer from hedgers to speculators (authors' reading)", "E3", "FT: L01 L02 L03 (gross/simulated); AB/S contrary L04; AB L05 net-of-fee null; S L06 weak 2010s",
    "Moderate", "High if a net effect exists (diversified, scalable, low correlation to equities); unproven net",
    "AQR factor returns free; futures histories paid; ETF/index free-low cost",
    "Prospective proof infeasible (IR 0.3 needs about 70 years); evidence must be long history plus pre-registered replication; effective independent bets 3.8-8.7 [A]",
    "Futures costs small per trade; CTA net-of-fee excess insignificant 1994-2012 (L05); CFD financing would be material", "Monthly rebalance; futures or micro futures or CFD; margin and rolls",
    "Positive skew, long drawdowns, crowding; 2010s weak (S)", "High", "High at fund level; capacity at retail not binding",
    "Micro futures via futures broker; CFDs; ETF/ETC subset", "Contested: L04 questions statistical reliability; 2010s weak", "WATCH", "2",
    "Read L04 in full text; desk-cost a retail futures route; no data needed to decide whether to proceed", "L01 L02 L03 L04 L05 L06")
add("R02", "Trend / allocation", "Long/flat trend filter on a passive multi-asset core (two literature-fixed rules)", "UCITS ETFs: global equity, bonds, real estate, commodities, cash",
    "Momentum plus drawdown control through exit to cash", "E2", "FT-a: L07 (single-author, no inference seen); FT: L01-L03 for the underlying effect; [A] tax and cost drag",
    "Moderate", "Medium (likely risk reduction, not return enhancement) [I]", "Free long-history index/academic series; ETF history free-low cost; licence terms to check",
    "Monthly data; benefit measured as drawdown and return versus passive benchmark; IR 0.3 would need decades, so judged on long history with held-out period", "Low (monthly, ETF spreads, platform fees); tax on switching outside wrappers [B]",
    "One decision a month; hours of operations", "Whipsaw; lag at turning points; cash drag; benefit concentrated in few episodes (2008, 2000-02) [I]", "Low", "High", "UCITS ETFs in ISA/SIPP",
    "Author-reported to 2012/13; later unreviewed", "PRIORITY-GATE", "2",
    "Pre-register two rules and held-out period; acquire free long-history data after licence check (requires authorisation)", "L07 L01 L02 L34")
add("R03", "Trend", "Equity-index trend as standalone strategy", "6-10 equity indices", "As R01", "E3", "FT: L01 (component); [A] N_eff 1.2-1.5", "Moderate", "Low standalone", "Index data free-low cost",
    "Effective independent bets 1.2-1.5; infeasible standalone", "Low", "Monthly", "Equity beta overlap", "Low", "High", "ETF/CFD/micro futures", "As R01", "MERGED-INTO-R01", "2", "None (component of R01/R02)", "L01")
add("R04", "Trend / carry", "Commodity trend and term-structure signals", "Energy, metals, agricultural futures", "Hedging pressure; backwardation/contango", "E2", "AB: Gorton-Rouwenhorst, Miffre-Rallis, Koijen (earlier session, abstract level); FT: L01 (component)",
    "Moderate", "Low-Medium", "Futures histories paid", "Energy N_eff 1.3-1.9; agriculture 2.2-3.4 [A]", "Roll, spread, ETC contango drag", "Futures broker", "Supply shocks, roll risk", "Medium", "Medium",
    "ETCs (roll drag), CFDs on futures", "Unreviewed", "WATCH", "1", "Literature step: full-text commodity carry/trend evidence and costs", "L01 L09")
add("R05", "Trend / carry", "Government-bond trend and carry", "Developed government bond futures, gilts, bond ETFs", "Momentum and carry in rates", "E2", "FT: L01 (bond futures component); AB: L09",
    "Moderate", "Low-Medium (also a diversifier in R02)", "Yield curves free; futures paid", "N_eff 1.3-1.9 [A]", "Low for ETFs", "Monthly", "Rate-regime shifts (2022)", "Low", "High", "Gilts, UCITS bond ETFs, bond CFDs", "Unreviewed", "WATCH", "1",
    "Literature step", "L01 L09")
add("R06", "FX technical", "Daily technical rules in FX", "Currency pairs, daily", "Under-reaction; central bank interventions (as discussed in the literature) [B]", "E2", "AB: L22 (Hsu et al. positive and varying; Neely-Weller intraday null)",
    "Weak-Moderate", "Low", "Held for 7 USD pairs (H1/H4); daily derivable", "Daily frequency; N_eff 1.35-2.5; qualification slow", "Spread and financing on CFDs", "Existing venue", "Time-varying", "Medium", "Low",
    "Spot FX CFD", "Varies by period and currency group (L22)", "INCONCLUSIVE", "1", "Full-text of Hsu et al. including cost treatment (literature step)", "L22")
# ---- Carry / value / cross-sectional ---------------------------------------------------------------------------------------------------------------
add("R07", "FX carry", "G10 currency carry", "G10 currencies vs USD; forwards or CFD financing", "Risk compensation, peso events, price pressure (L20)", "E3", "FT-a: L19 L20; FT: L18 for the sibling momentum effect",
    "Moderate", "Medium (if CFD financing does not absorb the differential)", "Low-cost daily FX; interest-rate series free", "Monthly; N_eff 1.4-2.7 [A]; crash risk makes inference fragile", "Retail CFD financing is policy rate +/- admin fee; may erase the differential [A]",
    "Monthly; CFD overnight financing is the carry mechanism", "Crash risk in funding unwinds; negative skew; dollar-exposure part carries the abnormal return (L19)", "Medium", "Medium", "Spot FX CFD; rollover financing", "Post-2010 unreviewed", "FEASIBILITY", "2",
    "Desk arithmetic: published differential versus retail financing schedule (no data, no backtest)", "L19 L20")
add("R08", "FX momentum", "Cross-sectional currency momentum", "Up to 48 currencies vs USD, monthly", "Under/overreaction; partially transaction costs", "E3", "FT: L18", "Moderate", "Medium-Low",
    "Daily/monthly FX low-cost; our store holds 7 USD pairs only", "N_eff small; gross Sharpe up to 0.95 for 1-month formation (L18)", "Bid-ask adjustment lowers profits significantly (L18)", "Monthly; many currencies", "Crashes (momentum), high-cost currencies", "Medium", "Low-Medium",
    "FX CFD majors only", "Sample to 2010", "WATCH", "2", "Literature step on post-2010 and net-of-cost results", "L18")
add("R09", "Cross-asset carry", "Carry across asset classes", "Equities, bonds, FX, commodities, options", "Return if prices unchanged; risk premium", "E2", "AB: L09 (full text not read)", "Moderate", "Medium",
    "Mixed free/paid", "Unknown", "Unknown", "Monthly", "Carry crashes", "Medium", "High", "Mostly futures", "Unreviewed", "WATCH", "1", "Full-text read of L09", "L09")
add("R10", "Commodity carry", "Commodity roll yield / term-structure", "Commodity futures; ETCs", "Hedging pressure; insurance for producers", "E2", "AB: Gorton-Rouwenhorst, Miffre-Rallis, Koijen", "Moderate", "Low-Medium", "Futures paid",
    "N_eff 1.3-3.4 [A]", "ETC roll drag; CFD spreads on energy 2.8-3 points [S]", "Futures broker", "Contango drag", "Medium", "Medium", "ETC/CFD", "Unreviewed", "WATCH", "1", "Literature step", "L09")
add("R11", "Rates carry", "Bond carry and roll-down", "Government bonds", "Term premium", "E2", "AB: L09", "Moderate", "Low-Medium", "Free yield curves", "N_eff 1.3-1.9 [A]", "Low via ETFs", "Monthly", "Rate shocks", "Low", "High",
    "Bond ETFs/gilts", "Unreviewed", "WATCH", "1", "Literature step", "L09")
add("R12", "Cross-asset value/momentum", "Value and momentum across asset classes", "Eight markets/asset classes", "Under-reaction; value risk", "E2", "AB: L08 (full text not read)", "Moderate", "Medium", "Mixed", "Unknown",
    "Not established in abstract", "Monthly", "Common factor structure", "Medium", "High", "Futures/ETFs", "Post-publication decay in equities (L10)", "WATCH", "1", "Full-text read of L08", "L08 L10")
add("R13", "Equity anomalies", "Cross-sectional single-stock anomalies (long/short)", "U.S. and international stocks", "Mispricing, risk, limits to arbitrage", "E2", "FT: L11 (64% fail at 5%); FT: L12 (98% of 161 clear predictors replicate); AB: L10 L13",
    "Moderate", "Low for retail (costs, shorting, microcaps)", "Survivorship-free equity data paid", "Large cross-section; many effective bets; but decayed", "Chen-Velikov: spreads wipe out most post-publication returns (as cited in L12) [S]", "Long/short, many names", "Factor crashes",
    "High", "Medium", "Directly held shares (long only); share CFDs", "Partial decay (L10 L12); decline reliable in US only (L13)", "UNSUPPORTED-FOR-RETAIL", "1", "Preserve; revisit only through factor ETFs (R14)", "L10 L11 L12 L13 L14")
add("R14", "Equity factors", "UCITS factor ETF tilts (value, momentum, quality, low volatility)", "UCITS smart-beta ETFs", "As R13, low-turnover implementation", "E1", "[B] product evidence not reviewed; L14 (low-turnover anomalies keep net spreads)", "Moderate",
    "Low-Medium", "ETF histories short (about 10-15 years)", "Short histories; weak power", "Fund charges higher than market funds [A]", "Buy and hold", "Factor drought", "Low", "High", "UCITS ETFs", "Unknown", "INCONCLUSIVE", "1", "Literature step on ETF net performance", "L14")
add("R15", "Risk premia", "Low-risk / betting-against-beta", "Equities and other assets", "Leverage constraints", "E1", "[B] not retrieved this session", "Moderate", "Unknown", "Mixed", "Unknown", "Unknown", "Long/short leverage", "Unknown", "Medium", "Medium", "Low-vol ETFs", "Unknown", "UNVERIFIED-BACKGROUND", "1",
    "Literature step", "")
# ---- Mean reversion --------------------------------------------------------------------------------------------------------------------------------
add("R16", "Mean reversion", "Short-term equity reversal as liquidity provision", "Single stocks and industry portfolios, daily-weekly", "Compensation for supplying liquidity, high when VIX is high", "E2", "FT-a: L16", "Moderate", "Low for demanders; accrues to liquidity providers",
    "Paid intraday/daily equity data", "High frequency, many names; conditional on VIX", "High turnover; costs largest exactly when returns are highest [I]", "Intraday liquidity provision", "Liquidity crises", "High", "Medium", "None practical", "Time-varying (L16)",
    "UNSUPPORTED-FOR-RETAIL", "1", "Preserve", "L14 L16")
add("R17", "Mean reversion", "Equity pairs trading", "Matched stock pairs", "Relative-value convergence", "E2", "AB: L17", "Moderate", "Low", "Daily equity data (paid for survivorship-free)", "Modest net edge after costs: about 30 bp/month (L17)",
    "Commissions, impact, short fees", "Shorting, many pairs", "Convergence failures", "Medium", "Low", "Share CFDs", "Decayed (L17)", "REJECTED-ON-COST", "1", "Preserve", "L17")
add("R18", "FX intraday", "Eight H1/H4 USD-pair hypotheses (Stage 1)", "Seven USD pairs, H1/H4", "Various (session, continuation, reversal)", "E0", "Stage 1 results: NOT_ESTABLISHED for all eight; fix-time pattern is a dealer premium (L21)", "Weak", "None demonstrated",
    "Held", "ESS and power per Stage 1", "Spread 5-22% of a 1-4 hour move [A]", "Existing", "Not established", "Medium", "Low", "FX CFD", "Not established", "CLOSED-FX-UNIVERSE", "5", "Preserve all specifications, results and unresolved findings", "L21 L22")
add("R19", "FX value", "Long-run FX value / PPP reversion", "Currencies, years", "Slow real-exchange-rate mean reversion", "E1", "[B] not retrieved", "Moderate", "Unknown", "Free macro data", "Very low frequency; decades needed", "Low", "Annual", "Long deviations", "Low", "Medium",
    "FX CFD", "Unknown", "UNVERIFIED-BACKGROUND", "1", "Literature step", "")
# ---- Microstructure and intraday ----------------------------------------------------------------------------------------------------------------------
add("R20", "Intraday", "Intraday momentum: first half-hour predicts last half-hour", "Equity index ETFs/futures; 60+ futures", "Informed trading; gamma hedging by option market makers and leveraged ETFs", "E3", "FT: L23 (11 ETFs, 1993-2013); FT: L24 (60+ futures, 1974-2020), gross",
    "Moderate-Strong (observable state variable)", "Medium (one trade a day, several markets)", "Intraday data paid; index CFD prices available at the venue", "Daily decisions; highly correlated markets; years to 500 effective trades 2.4-5.8 [A]; power at Sharpe 0.2-0.8: 10-155 years [A]",
    "Authors state gain survives costs; magnitude n/r; retail CFD spread and funding untested", "Daily open/close timing", "Event-driven, mechanism may weaken as option markets change [I]", "Medium", "Medium", "Index CFD/spread bet; ETFs", "Post-2013 n/r", "FEASIBILITY", "2",
    "Desk arithmetic: retail index CFD spread versus the published edge; verify persistence in later literature", "L23 L24")
add("R21", "FX microstructure", "USD returns around the major FX fixes", "USD pairs around Tokyo, ECB, London fixes", "Dealer liquidity provision; demand pressure", "E3", "FT: L21 (earlier session)", "Strong", "None for a liquidity demander", "H1 held", "Frequency-feasible; effect about 2 bp", "Demander cost-adjusted returns significantly negative (L21)",
    "Intraday timing", "Cost", "Medium", "Low", "FX CFD (demander)", "Smaller 2014-19", "UNSUPPORTED-FOR-RETAIL", "6", "Preserve", "L21")
add("R22", "FX microstructure", "Order flow and dealer inventory effects", "FX spot", "Information in signed order flow", "E1", "[B] primary sources not retrieved this session", "Moderate", "Unknown", "Order flow not available at retail", "n/a", "n/a", "Dealer-level data", "n/a", "High", "Low",
    "None", "Unknown", "UNVERIFIED-BACKGROUND", "1", "Literature step (feasibility only)", "")
add("R23", "FX microstructure", "Cross-currency lead-lag / triangular relationships", "Crosses and majors", "Latency-bound price discovery", "E1", "[B]; WP27 judged sub-minute", "Weak for retail", "None", "Tick data", "n/a", "Latency", "Co-location", "n/a", "High", "Low", "None", "n/a", "REJECTED-ON-FEASIBILITY", "1", "Preserve", "")
add("R24", "FX microstructure", "Round-number and stop-cluster effects", "FX", "Order clustering at round numbers", "E1", "[B]; WP27 'literature-supported but dated'", "Weak-Moderate", "Unknown", "M5/M15 history not held", "Unknown", "Spread", "Intraday", "Unknown", "Medium", "Low", "FX CFD", "Dated", "UNVERIFIED-BACKGROUND", "1", "Literature step", "")
add("R25", "Liquidity/volatility", "Volatility- and liquidity-state conditioning", "Any", "Premia vary with market stress (L16)", "E2", "FT-a: L16", "Moderate", "Conditioning variable, not a strategy", "VIX free", "n/a", "n/a", "n/a", "n/a", "Low", "High", "n/a", "Time-varying", "STATE-VARIABLE", "1", "Use as a robustness conditioning variable in future studies", "L16")
# ---- Announcements / macro -------------------------------------------------------------------------------------------------------------------------
add("R26", "Announcements", "Pre-FOMC announcement drift", "S&P 500, 24 hours before scheduled FOMC announcements", "Risk premium for resolution of uncertainty or other (unresolved)", "E2", "FT: L25; S: L26 (disappeared after about 2015 on some definitions)", "Moderate", "None now", "Free", "8 events a year: 62-94 years to ESS 500 [A]",
    "One round trip per event", "Event calendar", "Decayed", "Low", "Low", "Index CFD/ETF", "Disappeared or reduced after publication (L26)", "DECAYED", "1", "Preserve as decay case study", "L25 L26")
add("R27", "Announcements", "Macroeconomic announcement surprises in FX and rates", "FX majors, rates", "Information incorporation, liquidity withdrawal", "E1", "[B] primary sources not retrieved this session", "Moderate", "Unknown", "Point-in-time consensus data paid; tick data", "Few events; N_eff small", "Spreads widen at release", "Seconds-minutes execution", "Gap risk", "High", "Low",
    "FX CFD (wide spreads)", "Unknown", "UNVERIFIED-BACKGROUND", "1", "Literature step", "")
add("R28", "Macro", "Macro-regime allocation (growth/inflation regimes)", "Multi-asset", "Asset returns depend on growth/inflation regime", "E1", "[B] not retrieved", "Moderate", "Unknown", "Free macro data (revisions problem)", "Few regime changes; weak power", "Low", "Monthly", "Regime misclassification", "High", "High", "ETFs",
    "Unknown", "UNVERIFIED-BACKGROUND", "1", "Literature step; point-in-time vintage data issue", "")
# ---- Seasonality -----------------------------------------------------------------------------------------------------------------------------------
add("R29", "Seasonality", "Same-calendar-month return seasonality", "Stocks, anomalies, commodities, international indices", "Common factors (unresolved)", "E2", "FT: L27 (13% a year, 1963-2011, stock long/short)", "Weak-Moderate", "Low", "Stock data paid; index data free", "Annual cycle: 1 observation a year per market; weak power",
    "Long/short stock portfolio costly; index version n/r", "Monthly", "Unknown", "Medium", "Low", "Index ETFs (index version only)", "Post-2011 n/r", "INCONCLUSIVE", "1", "Retrieve index-level results in L27", "L27")
add("R30", "Seasonality", "Calendar anomalies (turn-of-month, Halloween, day-of-week)", "Indices", "Behavioural/cash-flow timing", "E1", "[B] not retrieved; data-snooping literature [B]", "Weak", "Low", "Free", "Annual events; weak power", "Low", "Calendar", "Data-snooping risk high", "Low", "Low", "ETFs", "Unknown", "UNVERIFIED-BACKGROUND", "1", "Literature step with multiple-testing view", "L15")
# ---- Positioning and flows -------------------------------------------------------------------------------------------------------------------------
add("R31", "Positioning", "Futures open interest / hedging pressure", "Commodities strongest; currencies, bonds, stocks weaker", "Hedging demand and limited risk-bearing capacity", "E2", "FT-a: L28", "Moderate", "Low-Medium", "CFTC/exchange data free (open interest); sample from 1966 for commodities", "Monthly; few markets",
    "n/r", "Monthly", "Unknown", "Medium", "Medium", "Futures/ETC", "n/r", "WATCH", "1", "Read effect sizes and out-of-sample tests in L28", "L28")
add("R32", "Positioning", "CFTC COT speculative-position extremes in FX and commodities", "FX futures, commodities", "Crowding and positioning reversals", "E1", "[B] primary sources not retrieved", "Moderate", "Unknown", "CFTC free; weekly with 3-day lag", "Weekly; few extremes", "Low", "Weekly", "Crowding", "Medium", "Medium",
    "FX CFD; futures", "Unknown", "UNVERIFIED-BACKGROUND", "1", "Literature step", "")
# ---- Sentiment -------------------------------------------------------------------------------------------------------------------------------------
add("R33", "Sentiment", "Aggregate investor sentiment as conditioning variable", "Stocks (hard-to-value and hard-to-arbitrage)", "Sentiment-driven mispricing and arbitrage limits", "E2", "FT-a: L29", "Moderate", "Low as a signal", "Index components from published sources", "Monthly; few cycles", "Low", "Monthly", "Regime", "Medium", "Low",
    "ETFs", "n/r", "STATE-VARIABLE", "1", "Use as conditioning variable only", "L29")
add("R34", "Sentiment", "Attention, text and social-media sentiment", "Crypto, stocks", "Attention-driven price pressure", "E1", "FT: L30 for Google/Twitter attention in Bitcoin; other text evidence [B] not retrieved", "Moderate", "Unknown", "Google Trends free; social data restricted/paid", "Short samples",
    "n/r", "Daily-weekly", "Unknown", "High", "Medium", "Varies", "Unknown", "UNVERIFIED-BACKGROUND", "1", "Literature step", "L30")
# ---- Crypto ----------------------------------------------------------------------------------------------------------------------------------------
add("R35", "Crypto", "Cross-sectional crypto factors (market, size, momentum)", "1,707 coins, 2014-2018, weekly", "Attention, limits to arbitrage, speculative demand [I]", "E2", "FT: L31", "Weak-Moderate", "Unknown (retail access limited)", "Exchange/aggregator data free-low cost; survivorship issues [B]",
    "Weekly; coin returns highly correlated (effective bets 1.2-1.6 for 20 coins [A])", "Not established; small illiquid coins dominate", "Exchange custody/ETN", "Extreme volatility; exchange risk; regulatory risk", "Medium", "Low", "Crypto ETNs on UK exchanges since 8 Oct 2025 (major coins) [S]; derivatives banned for retail [S]",
    "Post-2018 n/r", "WATCH", "1", "Literature step: post-2018 and net-of-cost evidence", "L30 L31")
add("R36", "Crypto", "Bitcoin time-series momentum and attention", "Bitcoin, Ripple, Ethereum", "Attention and momentum", "E1", "FT: L30 (single boom-bust cycle)", "Weak-Moderate", "Unknown", "Free-low cost", "Short, one cycle", "n/r", "Weekly", "Extreme", "Low", "Low", "Crypto ETN", "n/r", "WATCH", "1",
    "Literature step", "L30")
add("R37", "Crypto", "Cross-exchange crypto arbitrage", "Crypto spot", "Segmented markets", "E1", "[B] not retrieved", "Moderate", "Unknown (retail inaccessible)", "Exchange data", "n/a", "Transfer and exchange fees", "Capital at several exchanges", "Counterparty risk", "High", "Low", "None", "Unknown", "UNVERIFIED-BACKGROUND", "1",
    "Literature step", "")
# ---- Volatility and derivatives --------------------------------------------------------------------------------------------------------------------
add("R38", "Volatility", "Variance risk premium via option selling / covered calls", "Index options", "Compensation for bearing volatility risk", "E2", "FT: L32 (index-level, 1986-2013, Sharpe 0.33 versus 0.29)", "Moderate", "Low-Medium (risk transformation, not demonstrated alpha)", "Option histories paid",
    "One index; monthly; no power", "Spreads and commissions not retrieved", "Options-capable broker", "Negative skew, large tail losses", "Medium", "Medium", "Exchange options; covered-call ETFs [B]", "Unreviewed", "WATCH", "1", "Literature step: net-of-cost evidence and retail access", "L32")
add("R39", "Volatility", "Long VIX exchange-traded products", "VIX ETPs", "Hedge against equity crashes", "E3", "S: L33 (Whaley); FT-a: L33 (Christensen et al.) negative economic value", "Moderate", "None (negative expected return from roll)", "VIX futures paid", "n/a", "Roll yield; index fell more than 93% since inception [S]", "ETP", "Decay", "Low", "Medium",
    "UK/EU listed ETPs [B]", "Persistent negative", "REJECTED-ON-COST", "1", "Preserve", "L33")
add("R40", "Volatility", "Short VIX products", "Inverse VIX ETPs", "Harvests the VIX roll", "E1", "[B] inferred from L33; no direct source", "Moderate", "Unknown (tail loss)", "Paid", "n/a", "n/r", "ETP", "Catastrophic tail events [B]", "Low", "Low", "Restricted for retail [B]", "n/a", "REJECTED-ON-RISK", "1", "Preserve", "L33")
add("R41", "Volatility", "Volatility-managed portfolios (scale exposure inversely to recent volatility)", "Equity and multi-asset portfolios", "Risk-return relationship, leverage constraints", "E1", "[B] not retrieved", "Moderate", "Unknown", "Free index data", "Monthly; testable on long history", "Low", "Monthly", "Unknown", "Low", "High", "ETFs", "Unknown", "UNVERIFIED-BACKGROUND", "1",
    "Literature step", "")
# ---- Portfolio construction and allocation ----------------------------------------------------------------------------------------------------------
add("R42", "Portfolio", "Passive diversified core (benchmark)", "Global equity UCITS ETF + hedged global aggregate bond UCITS ETF", "Market risk premia", "E3", "Control; costs [S] (ongoing charge 0.08%-0.22%, conflicting sources)", "Strong", "Baseline", "Free-low cost", "Not a hypothesis", "About 0.1-0.25% [S]", "Annual rebalance", "Market drawdowns",
    "Low", "High", "UCITS ETFs", "n/a", "CONTROL", "2", "Freeze benchmark definition (management approval)", "L34")
add("R43", "Allocation", "Optimised versus equal-weight allocation", "Multi-asset", "Diversification", "E2", "AB: L34", "Moderate", "Low", "Free", "Estimation error dominates", "Low", "Annual", "Estimation error", "Low", "High", "ETFs", "n/a", "WATCH", "1", "Use 1/N as the null in portfolio tests", "L34")
add("R44", "Allocation", "Risk-parity / volatility-weighted allocation", "Multi-asset", "Leverage aversion", "E1", "[B] not retrieved", "Moderate", "Unknown", "Free", "Monthly; long history", "Leverage financing", "Monthly", "Rate sensitivity (2022)", "Medium", "High", "ETFs (unlevered version)", "Unknown", "UNVERIFIED-BACKGROUND", "1", "Literature step", "")
add("R45", "Allocation", "Dual-momentum / rotation tactical allocation", "ETF rotation", "Momentum", "E1", "[B] practitioner-origin; peer-reviewed evidence not retrieved", "Weak-Moderate", "Unknown", "Free", "Monthly; data-snooping risk high", "Low", "Monthly", "Whipsaw", "Low", "High", "ETFs", "Unknown",
    "UNVERIFIED-BACKGROUND", "1", "Literature step with trial counting", "L15 L07")
add("R46", "Implementation", "Cost-, tax- and wrapper-aware portfolio implementation", "UK retail portfolios", "Net-of-cost and net-of-tax return capture", "E1", "[A] no research done; regulatory facts only", "Strong", "Medium (net value is what the user keeps)", "Fund and platform fee pages free", "Deterministic arithmetic", "Core", "Annual", "Tax and regulatory change", "Low", "High", "ISA/SIPP/GIA", "n/a", "ENGINEERING-ENABLER", "1",
    "Specify cost/tax model only if an overlay passes its gate", "")


if __name__ == "__main__":
    raise SystemExit("wp31_register.py is the frozen v1 content source (commit 420f27b). Run wp34_register_v2.py, which imports these rows, adds the D1 evidence-separation columns and writes the live register.")
    with open(ROOT / "ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(R)
    from collections import Counter
    print(len(R), "rows;", dict(Counter(r["status"] for r in R)))
    print(dict(Counter(r["evidence_grade"] for r in R)))
