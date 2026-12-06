# Project Alpha — Empirical Research Library (WP30)

Desk research only (2026-12-06). No market data were downloaded, no strategy was backtested, no provider API or credential was used. PDFs of open working papers were retrieved for reading only and are not stored in the repository. This is a **living** library: entries are added, never deleted; an entry whose evidence weakens is re-graded, not removed.

**Revision 2 (2026-12-06, management mandate D1/D2).** Entries L35–L39 added; section 4 extended with contrary evidence; section 6 records what could not be obtained and the *precise empirical question* each gap leaves (an unobtained source is an open question, not evidence of absence); section 7 lists backlog research areas (no engineering); section 8 records dated implementation facts (prices, platform terms, regulation) kept apart from the literature, with their conflicts. L01–L34 are unchanged.

## 1. How to read an entry

**Verification tags (read this before trusting any number).**
| Tag | Meaning |
|---|---|
| **[FT]** | Full text retrieved this session and **targeted passages read** (abstract, introduction, headline tables, cost and robustness passages found by keyword search). I did **not** read these papers cover to cover; a result I did not find is recorded as "n/r" (not retrieved), never as "absent". |
| **[FT-a]** | Full text retrieved but only the abstract and introduction were checked. |
| **[AB]** | Bibliographic record, abstract or search-result summary only. Treat as a lead. |
| **[S]** | Secondary summary (blog, search snippet, another paper's description). |
| **[B]** | My background knowledge, not verified this session. |
| **[I]** | My interpretation, not a published statement. |
| **[A]** | Assumption or estimate. |

Paywalled journal versions could not be read. Where a working-paper version was read, numbers may differ from the published version. "Gross" means before transaction costs and financing; "net" means after them; I record which one a number is.

**Fields recorded for each finding (WP30):** question · markets/instruments · mechanism · evidence period · sample size · reported effect · gross/net performance · cost assumptions · statistical methodology · independent replication · persistence/deterioration · retail feasibility · data requirements · limitations.

## 2. Index
| ID | Finding | Area | Basis |
|---|---|---|---|
| L01 | Time-series momentum in 58 futures (Moskowitz, Ooi, Pedersen 2012) | Trend | FT |
| L02 | A century of trend following (Hurst, Ooi, Pedersen; AQR 2014 update) | Trend | FT |
| L03 | Two centuries of trend following (Lemperiere et al. 2014) | Trend | FT |
| L04 | Time-series momentum: is it there? (Huang, Li, Wang, Zhou 2020) | Trend (contrary) | AB/S |
| L05 | CTA returns net of fees (Bhardwaj, Gorton, Rouwenhorst 2014) | Trend (net) | AB |
| L06 | Weak 2010s for trend (AQR 2019; Babbedge–Kerson 2019) | Trend (persistence) | S |
| L07 | A quantitative approach to tactical asset allocation (Faber) | Allocation | FT-a |
| L08 | Value and momentum everywhere (Asness, Moskowitz, Pedersen 2013) | Cross-asset | AB |
| L09 | Carry (Koijen et al. 2018) | Cross-asset | AB |
| L10 | Does academic research destroy return predictability? (McLean, Pontiff 2016) | Equity anomalies | AB (+ L12) |
| L11 | Replicating anomalies (Hou, Xue, Zhang 2020) | Equity anomalies | FT |
| L12 | Open source cross-sectional asset pricing (Chen, Zimmermann 2022) | Equity anomalies | FT |
| L13 | Anomalies across the globe (Jacobs, Müller 2020) | Equity anomalies | AB |
| L14 | Costs of anomalies (Lesmond et al. 2004; Novy-Marx, Velikov 2016; Chen–Velikov as cited) | Costs | AB/S |
| L15 | Multiple-testing hurdles (Harvey, Liu, Zhu 2016; Bailey, López de Prado) | Method | AB |
| L16 | Evaporating liquidity (Nagel 2012) | Mean reversion | FT-a |
| L17 | Pairs trading (Do, Faff 2010, 2012) | Mean reversion | AB |
| L18 | Currency momentum strategies (Menkhoff et al. 2012) | FX | FT |
| L19 | The carry trade: risks and drawdowns (Daniel, Hodrick, Lu 2014) | FX | FT-a |
| L20 | Carry trade and momentum in currency markets (Burnside, Eichenbaum, Rebelo 2011) | FX | FT-a |
| L21 | USD returns around FX fixes (Krohn, Mueller, Whelan 2024) | FX microstructure | FT (earlier session) |
| L22 | Technical rules in FX (Hsu, Taylor, Wang 2016; Neely, Weller 2003) | FX technical | AB |
| L23 | Market intraday momentum (Gao, Han, Li, Zhou 2018) | Intraday | FT |
| L24 | Hedging demand and market intraday momentum (Baltussen et al. 2021) | Intraday | FT |
| L25 | The pre-FOMC announcement drift (Lucca, Moench 2015) | Announcements | FT |
| L26 | The disappearing pre-FOMC drift (Kurov, Wolfe, Gilbert 2021) | Announcements (persistence) | S |
| L27 | Return seasonalities (Keloharju, Linnainmaa, Nyberg 2016) | Seasonality | FT |
| L28 | Futures market interest (Hong, Yogo 2012) | Positioning | FT-a |
| L29 | Investor sentiment in the stock market (Baker, Wurgler 2007) | Sentiment | FT-a |
| L30 | Risks and returns of cryptocurrency (Liu, Tsyvinski 2021) | Crypto | FT |
| L31 | Common risk factors in cryptocurrency (Liu, Tsyvinski, Wu 2022) | Crypto | FT |
| L32 | Covered call strategies: one fact and eight myths (Israelov, Nielsen 2014) | Volatility | FT |
| L33 | VIX products: Whaley 2013 (via summary) and Christensen et al. 2019 | Volatility | S/FT-a |
| L34 | Optimal versus naive diversification (DeMiguel, Garlappi, Uppal 2009) | Allocation | AB |
| L35 | The trend is your friend: time-series momentum across equity and commodity markets (Georgopoulou, Wang, *Review of Finance* 2017) | Trend | FT-a |
| L36 | On the performance of volatility-managed portfolios (Cederburg, O'Doherty, Wang, Yan, *J. Financial Economics* 2020) | Volatility / allocation (contrary) | FT-a |
| L37 | A trend factor for the cross-section of cryptocurrency returns (Fieberg, Liedtke, Poddig, Walker, Zaremba, *JFQA* 2025) | Crypto | FT-a |
| L38 | Beat the market: an effective intraday momentum strategy for SPY (Zarattini, Aziz, Barbon 2024 working paper) | Microstructure (commercial authors) | FT-a |
| L39 | FCA rules on retail crypto exchange-traded notes and crypto derivatives (official statements, retrieved 2026-12-06) | Regulation | V (official) |
| L40 | Intraday time-series momentum: global evidence and links to market characteristics (Li, Sakkas, Urquhart) | Microstructure | FT-a |
| L41 | Volatility-managed portfolios (Moreira, Muir, *Journal of Finance* 2017) | Volatility / allocation (pro side) | FT-a |

## 3. Entries

### L01 — Time-series momentum, 58 futures (Moskowitz, Ooi, Pedersen, *J. Financial Economics* 2012) [FT]
* **Question.** Does an instrument's own past excess return predict its future return?
* **Markets.** 58 liquid futures and forwards: equity indices, currencies, commodities, government bonds.
* **Mechanism.** Initial under-reaction and delayed over-reaction (the paper cites sentiment theories); speculators profit from time-series momentum at the expense of hedgers (authors' reading of positioning data).
* **Period / sample.** January 1985–December 2009 for the main tests; a 1966–1985 extension with fewer instruments. 58 instruments, monthly.
* **Effect.** Positive predictability from the past 12 months in each of the 58 contracts; a diversified portfolio has an annual Sharpe ratio above one, about 2.5 times the equity market's, with little exposure to standard factors. 1966–85 out-of-sample: Sharpe about 1.1, statistically significant.
* **Gross / net.** Headline instrument Sharpe ratios are **gross**. Portfolio net-of-cost treatment: n/r.
* **Costs.** Not extracted.
* **Method.** Pooled regressions with t-statistics clustered by month; sign regressions; per-instrument strategy with 12-month sign and ex ante 40% volatility scaling.
* **Replication.** Same-family follow-ups (L02, L03); contested by L04.
* **Persistence.** Sample ends 2009. See L02–L06 for later evidence.
* **Retail feasibility.** Futures-based. Retail ETF, CFD or micro-futures implementation not tested.
* **Data.** Multi-vendor futures histories (paid for a retail participant).
* **Limitations.** The authors manage trend-following products [I]; "liquid instruments" is a selection; gross; pooled tests are challenged in L04.

### L02 — A century of evidence on trend following (Hurst, Ooi, Pedersen, AQR 2014 update of the 2012 paper; published *J. Portfolio Management* 2017) [FT]
* **Question.** Is trend following a statistical fluke of recent decades?
* **Markets.** Four asset classes; the publisher page for the 2017 version describes 67 markets back to 1880 [S]. The version read ends December 2013.
* **Mechanism.** Behavioural under/over-reaction and risk transfer; not developed in the passages read.
* **Period / sample.** January 1880–December 2013, monthly, 134 years.
* **Effect (simulated).** Gross 14.9% a year; net of a hypothetical 2%/20% fee 11.2%; volatility 9.7%; net Sharpe 0.77; correlation with the S&P 500 0.00 and with 10-year bonds −0.04. Net Sharpe by decade ranged from 0.13 (1910s) to 1.70 (1970s); 1990s 0.98; **2000–2013 0.62** (gross 11.3%, net 7.9%).
* **Gross / net.** Both reported; hypothetical, simulated.
* **Costs.** Transaction costs from current per-asset-class estimates scaled up for earlier periods using Jones (2002), as the paper states; 2% management and 20% performance fee with high-water mark.
* **Method.** Rule-based simulation with 10% ex ante volatility target; descriptive statistics by decade; no formal inference in the passages read.
* **Replication.** L03 independently constructs a similar long series (another trend manager). L04 contests inference.
* **Persistence.** The paper reports stable performance across 134 years; the last period read is below the average.
* **Retail feasibility.** Hypothetical and fee-inclusive; not a retail CFD or ETF result.
* **Data.** Spliced from many sources, pre-futures periods use spot or proxy series; construction details n/r.
* **Limitations.** Hypothetical, simulated costs, data splicing, authors are trend managers [I]. **Conflict with real-world results:** the simulated 2000–13 Sharpe (0.62 net of fees) is much higher than the 2010–18 figures reported for actual trend indices in L06; plausible reasons are different periods, fees and costs actually incurred, instrument sets and implementation [I], not resolved here.

### L03 — Two centuries of trend following (Lemperiere, Deremble, Seager, Potters, Bouchaud; arXiv 2014) [FT]
* **Question.** How long and how stable is the excess return of trend following?
* **Markets.** Commodities, currencies, stock indices, bonds; futures since 1960 and spot series back to 1800 (commodities, indices).
* **Mechanism.** The authors argue the excess return is not a conventional risk premium and note correlation with long-volatility strategies.
* **Period / sample.** About 1800–2013; futures from 1960.
* **Effect.** t-statistic of excess returns about 5 since 1960 and about 10 since 1800, **after accounting for the upward drift of these markets**; the effect is stable across time and asset classes; predictability saturates for large signal values; the authors judge the recent weak period compatible with statistical fluctuation.
* **Gross / net.** Mainly gross signal tests; costs n/r.
* **Method.** Signal-based excess-return tests, drift-adjusted.
* **Replication.** Independent of L01/L02 in construction but from another trend-following manager (Capital Fund Management) [I].
* **Persistence.** Reported steady across two centuries.
* **Retail feasibility.** n/r.
* **Data.** Long spot series (public and proprietary mix; details n/r).
* **Limitations.** Authors' commercial interest; spot-series proxies; no cost or fee treatment retrieved.

### L04 — Time-series momentum: is it there? (Huang, Li, Wang, Zhou, *J. Financial Economics* 2020) [AB/S]
* **Question.** Is the statistical evidence for time-series momentum reliable?
* **Findings (abstract and summaries; full text blocked).** Asset-by-asset regressions show little in-sample or out-of-sample evidence; the pooled regression gives a large t-statistic that falls below the parametric (wild) and non-parametric (pairs) bootstrap critical values; a TSM strategy is profitable but performs about the same as a strategy based on the historical sample mean, which needs no predictability.
* **Why findings may differ from L01–L03 [I].** (i) L01 relies on pooled regressions, which can over-reject; L04 shows bootstrap critical values far above the nominal ones. (ii) A volatility-scaled long/short trend strategy earns a premium in markets with a positive historical drift even without predictability, so profit alone does not identify predictability. (iii) L01–L03 and L04 test different nulls. I have not verified these explanations in the full text.
* **Retail feasibility, data, cost.** n/r.
* **Limitations.** Basis is abstract and summaries only; this is the single most important contrary study to retrieve in full text.

### L05 — CTA returns net of fees (Bhardwaj, Gorton, Rouwenhorst, *Review of Financial Studies* 2014) [AB]
Funds 1994–2012: gross excess returns 6.1% a year; excess returns net of fees insignificantly different from zero. Costs: fund fees. Retail: n/a (fund level). Limitation: fund returns are not a simulation of the rule.

### L06 — The weak 2010s (AQR 2019 as summarised; Babbedge, Kerson 2019) [S]
SG Trend Index Sharpe 0.05 in 2010–2018 against 0.28 since 2000; Barclay CTA Index Sharpe about 0.1 (± 0.3) since March 2009. Second-hand figures; not verified in the originals.

### L07 — A quantitative approach to tactical asset allocation (Faber 2007; updated 2009, 2013) [FT-a]
* **Question.** Can a simple trend filter reduce the risk of holding risky asset classes?
* **Markets.** U.S. equities from 1900, then five asset classes (U.S. stocks, foreign stocks, bonds, real estate, commodities); each held long at an equal 20% weight when above its 10-month moving average, otherwise in cash.
* **Period.** Asset-class drawdowns reported for 1973–2012; U.S. equity timing since 1900.
* **Effect (author-reported).** Equity-like returns with bond-like volatility and drawdowns. Numbers n/r.
* **Costs, method, replication.** Costs treatment n/r; descriptive; the author checks other markets; there is no inferential test in the parts read.
* **Persistence.** Updated by the author to 2012/13; later behaviour not reviewed.
* **Retail feasibility.** High in principle (ETFs); tax on switching outside wrappers [B].
* **Limitations.** Single-author, not a refereed journal version in the file I read; the 10-month window may be a data-snooped choice [I]; no multiple-testing treatment seen.

### L08 — Value and momentum everywhere (Asness, Moskowitz, Pedersen, *Journal of Finance* 2013) [AB]
Value and momentum premia across eight markets and asset classes with a strong common factor structure. Costs, size, replication: n/r.

### L09 — Carry (Koijen, Moskowitz, Pedersen, Vrugt, *J. Financial Economics* 2018) [AB]
Carry predicts returns in global equities, bonds, currencies, commodities, Treasuries and options. Costs and capacity: n/r.

### L10 — Does academic research destroy return predictability? (McLean, Pontiff, *Journal of Finance* 2016) [AB]
97 return predictors; investors learn from publication and returns fall without disappearing. Chen and Zimmermann (L12) report that their larger data are quantitatively consistent with this: decay is partial and larger for predictors that were stronger in-sample [FT].

### L11 — Replicating anomalies (Hou, Xue, Zhang, *Review of Financial Studies* 2020; NBER WP 23394) [FT]
* **Question.** How many published equity anomalies replicate?
* **Markets/sample.** 447 anomaly variables (momentum 57, value-versus-growth 68, investment 38, profitability 79, intangibles 103, trading frictions 102), U.S. stocks.
* **Method.** Microcaps alleviated with NYSE breakpoints and value-weighted returns; success defined as significance at the 5% level (|t| ≥ 1.96).
* **Effect.** 286 anomalies (64%) insignificant, including 95 of 102 liquidity variables (93%); raising the cutoff to t ≥ 3 makes 380 (85%) insignificant; the significant ones have smaller magnitudes.
* **Why they differ from earlier studies.** Microcaps are 3% of market capitalisation but 60% of stocks and have the highest equal-weighted returns; many studies overweight them (the authors' explanation).
* **Costs.** The design is gross; trading frictions variables are analysed as predictors, not as costs.
* **Replication.** Conflicts with L12 (see Conflicts).
* **Retail feasibility.** Illustrates why small-cap, high-turnover anomalies are not retail opportunities.
* **Limitations.** Value weighting with NYSE breakpoints can under-test small-stock effects that are real but untradable [I].

### L12 — Open source cross-sectional asset pricing (Chen, Zimmermann, *Critical Finance Review* 2022; FEDS 2021-037) [FT]
* **Question.** Do published cross-sectional stock predictors reproduce?
* **Sample.** 319 characteristics; 161 clearly significant in the original papers; 44 with mixed evidence.
* **Effect.** 98% of the 161 reproduce at |t| > 1.96; the 44 mixed average t about 2; a regression of reproduced on original t-statistics has slope 0.90 and R² 83%. Returns decay post-publication but stay positive and the decay is larger for stronger in-sample predictors, in line with L10.
* **Costs.** The authors cite Chen and Velikov (2019) as finding that effective bid-ask spreads wipe out most post-publication returns for a large set of anomalies [S, as cited in an FT].
* **Why L11 and L12 differ [I].** L12 evaluates only predictors that the original papers reported as significant and uses the original construction; L11 imposes a uniform value-weighted, NYSE-breakpoint design and counts all variables. They answer different questions: "does the original claim reproduce?" versus "does it survive a stricter, large-cap-weighted design?"
* **Limitations.** Gross; about the existence of the premium, not its net capturability.

### L13 — Anomalies across the globe (Jacobs, Müller, *J. Financial Economics* 2020) [AB]
241 anomalies in 39 markets; the United States is the only country with a reliable post-publication decline in long/short returns; the authors conclude anomalies tend to represent mispricing rather than data mining and note barriers to arbitrage may segment markets. Costs: n/r.

### L14 — What costs do to anomalies (Lesmond, Schill, Zhou 2004; Novy-Marx, Velikov 2016; Chen–Velikov as cited) [AB/S]
Relative-strength strategies trade disproportionately in high-cost securities, creating "an illusion of trading profit opportunities" (Lesmond et al., abstract); most anomalies with under 50% monthly turnover keep significant net spreads when designed to limit costs, few higher-turnover ones do (Novy-Marx, Velikov). The implication for this programme: turnover and cost design decide whether an anomaly is a retail opportunity.

### L15 — Multiple testing and backtest overfitting (Harvey, Liu, Zhu 2016; Bailey, López de Prado 2014; Bailey et al. 2014) [AB]
After hundreds of tested factors a new one needs t > 3.0; the deflated Sharpe ratio and minimum backtest length rise with the number of trials. Reusable principle for every study in this library: **count the trials.**

### L16 — Evaporating liquidity (Nagel, NBER WP 17653; published *Review of Financial Studies* 2012) [FT-a]
Short-term equity reversal returns can be read as returns to liquidity provision; the expected return is strongly time-varying and predictable with the VIX, with conditional Sharpe ratios rising enormously during turmoil (such as 2007–09). Retail relevance: the profit accrues to liquidity providers at the time liquidity is scarcest; a retail liquidity demander is on the other side [I]. Costs, sample sizes: n/r.

### L17 — Pairs trading (Do, Faff, *Financial Analysts Journal* 2010; *Journal of Financial Research* 2012) [AB]
Profits of the simple rule, historically about 1% a month, declined; the authors attribute up to 70% of the decline to rising arbitrage risk. After commissions, market impact and short-selling fees, 1963–2009 profits are modest: about 30 basis points a month risk-adjusted for well-matched pairs in refined industry groups. Retail feasibility: low (short selling, many names).

### L18 — Currency momentum strategies (Menkhoff, Sarno, Schmeling, Schrimpf, *J. Financial Economics* 2012) [FT]
* **Question.** Do past winning currencies keep winning?
* **Markets/period.** Exchange rates against the U.S. dollar, January 1976–January 2010, a cross-section of up to 48 currencies, from a U.S. investor's viewpoint.
* **Effect.** Excess returns of about 6–10% a year for short holding periods; Sharpe ratios in the table up to about 0.95 for one-month formation and holding (gross); not explained by traditional risk factors; "partially explained by transaction costs"; behaviour consistent with under- and overreaction; returns are higher for currencies with high idiosyncratic volatility and in countries with high risk ratings; the paper compares momentum with carry and with technical rules (the degree of overlap with carry was not extracted).
* **Costs.** Bid-ask adjustment lowers profitability significantly because winner/loser portfolios tilt toward high-cost currencies; costs do not completely explain the effect (BIS working paper abstract) [AB].
* **Method.** Portfolio sorts, HAC and moving-block-bootstrap t-statistics.
* **Replication.** Related to L20; independent confirmation beyond the same-period literature n/r.
* **Retail feasibility.** Requires many currencies including illiquid ones; our store holds seven USD pairs.
* **Limitations.** Gross headline numbers; sample ends in 2010; costs are the key unknown.

### L19 — The carry trade: risks and drawdowns (Daniel, Hodrick, Lu, NBER WP 20433, 2014) [FT-a]
G10 carry trades: performance depends on base currency; dynamically spread-weighting and risk-rebalancing improves performance; equity, bond, FX, volatility and downside equity risks do not explain profitability; **dollar-neutral carry trades show insignificant abnormal returns while the dollar-exposure part earns significant abnormal returns**; option hedging reduces but does not eliminate abnormal returns. Numbers, costs: n/r.

### L20 — Carry trade and momentum in currency markets (Burnside, Eichenbaum, Rebelo, NBER WP 16942 / *Annual Review of Financial Economics* 2011) [FT-a]
Reviews three explanations for the profitability of carry and momentum: compensation for risk, peso events (rare disasters), and price pressure; the authors develop the price-pressure explanation. Numbers n/r.

### L21 — USD returns around FX fixes (Krohn, Mueller, Whelan, *Journal of Finance* 2024) [FT, read in an earlier session]
About 2 bp per window; dealers providing liquidity earn positive returns; the client-market liquidity demander's cost-adjusted returns are significantly negative. For a UK retail participant (a liquidity demander) this is a cost, not an opportunity. The 50%-of-spread result in the 2021 working paper is not verified in the published text.

### L22 — Technical rules in FX (Hsu, Taylor, Wang, *J. International Economics* 2016; Neely, Weller 2003) [AB]
Hsu et al.: 45 years, 30 currencies, 21,000+ rules, stepwise data-snooping test; abstract reports "substantial predictability and excess profitability" varying across periods and currency groups; cost treatment not stated in the abstract. Neely and Weller: intraday rules show no excess return after realistic costs. These are not necessarily in conflict because the horizons and cost treatments differ [I].

### L23 — Market intraday momentum (Gao, Han, Li, Zhou, *J. Financial Economics* 2018) [FT]
* **Question.** Does the first half-hour return predict the last half-hour return?
* **Markets/period.** S&P 500 ETF 1993–2013; the pattern is significant in all 11 ETFs tested (alternative indices such as the Dow, Nasdaq and Russell 2000) and in two international index futures.
* **Effect.** Predictive R² 1.6%; the effect is stronger on volatile, high-volume, recession and major-news days. Sign-timing strategy: 6.67% a year with 6.19% standard deviation (Sharpe 1.08) versus buy-and-hold Sharpe 0.29; certainty-equivalent gains about 6.4% a year for a risk-aversion-5 investor.
* **Costs.** (Corrected 2026-12-06: magnitude found.) After decimalisation (from July 2001) and using the TAQ ask (bid) at 15:30 with no spread at the closing print, the first-half-hour timing strategy falls from about 6.93% to 4.46% a year (2.47 points lower; standard deviation about 6.1%); the combined predictor falls by 1.22 points to 4.30%; the proportional ETF spread stabilised near 1.2bp after 2005. No commission, impact or financing. Retail CFD costs not tested.
* **Mechanism.** Informed trader behaviour (theory discussed in the paper).
* **Replication.** L24 (60+ futures, 1974–2020).
* **Persistence.** Post-2013 n/r in this paper; L40 extends the direction to 2017. The r12 predictor largely comes from the 2007-09 crisis; the r1 predictor is significant with or without it.
* **Data.** Intraday ETF or futures data (paid).
* **Limitations.** One daily trade per market; high correlation among the ETFs tested means few independent bets [I].

### L24 — Hedging demand and market intraday momentum (Baltussen, Da, Lammers, Martens, *J. Financial Economics* 2021) [FT]
Over 60 futures (equities, bonds, commodities, currencies), December 1974–May 2020: the return in the first 30 minutes predicts the last 30 minutes; the effect is linked to the gamma hedging demand of option market makers and leveraged ETFs and reverts over the next days. Gross; retail costs n/r. A mechanism with an observable state variable (gamma exposure) improves testability [I].

### L25 — The pre-FOMC announcement drift (Lucca, Moench, NY Fed Staff Report 512; *Journal of Finance* 2015) [FT]
S&P 500 rose on average 49 basis points in the 24 hours before scheduled FOMC announcements since 1994, about 80% of annual realised excess stock returns; the returns do not revert in later days. Roughly eight events a year. Costs: n/r.

### L26 — The disappearing pre-FOMC drift (Kurov, Wolfe, Gilbert, *Finance Research Letters* 2021) [S]
Reported to have essentially disappeared after 2015; Lucca–Moench's 2018 update (Liberty Street Economics) found it persisting only on press-conference days (about 40 bp). A cautionary example of a dramatic, mechanism-supported effect decaying after publication.

### L27 — Return seasonalities (Keloharju, Linnainmaa, Nyberg, *Journal of Finance* 2016; NBER WP 20815) [FT]
A long/short strategy selecting stocks on their same-calendar-month history earned 13% a year, 1963–2011 (NYSE/Amex/Nasdaq); similar seasonalities appear in anomalies, commodities, international stock indices and at the daily frequency; correlations between seasonality strategies are modest, suggesting different common factors; the authors argue seasonalities are not a distinct anomaly class. Costs: n/r. Retail: long/short stock portfolios are not retail-implementable; the index and commodity cases are the relevant ones and were not extracted.

### L28 — What does futures market interest tell us? (Hong, Yogo, *J. Financial Economics* 2012; NBER WP 16712) [FT-a]
Open interest is highly procyclical; growth in commodity open interest predicts commodity returns, bond returns and the short rate after controlling for other predictors; effects in currency, bond and stock markets are weaker; open interest is a more powerful predictor than past prices. Commodity sample from 1966, others from 1984. Effect sizes, costs: n/r.

### L29 — Investor sentiment in the stock market (Baker, Wurgler, *J. Economic Perspectives* 2007; NBER WP 13189) [FT-a]
Aggregate sentiment affects the cross-section more for hard-to-value and hard-to-arbitrage stocks; the paper recounts the late-1990s episode. No stand-alone tradable rule in the passages read; sentiment is more of a conditioning variable than a signal [I].

### L30 — Risks and returns of cryptocurrency (Liu, Tsyvinski, *Review of Financial Studies* 2021; NBER WP 24877) [FT]
Bitcoin from January 2011, Ripple and Ethereum from later dates, to May 2018. Weekly Bitcoin mean return 3.79% with a standard deviation of 16.64%. Momentum over 1–4 week horizons: at one week the top-quintile Sharpe ratio is 0.45 and the bottom 0.19; attention proxies (Google searches, Twitter) predict returns, a one-standard-deviation Google increase being followed by a 2.3% higher two-week-ahead Bitcoin return. Costs, shorting, capacity: n/r. A single boom-bust cycle; three coins.

### L31 — Common risk factors in cryptocurrency (Liu, Tsyvinski, Wu, *Journal of Finance* 2022; NBER WP 25882) [FT]
1,707 coins, 2014–2018 (weekly). A three-factor model (market, size, momentum) captures cross-sectional expected returns; nine factor long/short strategies earn significant excess returns and are explained by the three-factor model. Costs, shorting feasibility, survivorship: n/r in the passages read. Five years, one cycle; small illiquid coins dominate the count.

### L32 — Covered call strategies: one fact and eight myths (Israelov, Nielsen, *Financial Analysts Journal* 2014) [FT]
1 July 1986–31 December 2013: CBOE BXM excess return 4.4%, volatility 13.4%, Sharpe 0.33, worst drawdown −43.0% versus S&P 500 5.4%, 18.5%, 0.29 and −61.7%. The authors state that a covered call is long equity plus short volatility, earning the equity risk premium and the volatility risk premium. Limitation: the Sharpe difference of 0.04 has no stated standard error; the figure is index-level.

### L33 — VIX exchange-traded products (Whaley, *J. Derivatives* 2013, via summaries [S]; Christensen, Christiansen, Posselt, CREATES WP 2019-14 [FT-a])
Summaries of Whaley: VIX Short Term Total Return Futures Index fell by more than 93% since inception (CAGR −34.8%), the VIX futures curve sloping upward about 80% of the time. Christensen et al.: for investors who cannot short sell, adding VIX ETPs to stock-bond portfolios has negative economic value; results are mixed when short selling is allowed. Retail feasibility of long exposure: poor on this evidence.

### L34 — Optimal versus naive diversification (DeMiguel, Garlappi, Uppal, *Review of Financial Studies* 2009) [AB]
Across 14 optimisation models and seven datasets, none consistently beat the 1/N rule out of sample on Sharpe ratio, certainty-equivalent return or turnover, because estimation error offsets the gain. Estimation windows for mean-variance to beat 1/N are about 3,000 months for 25 assets (per the listing). Implication: sophisticated allocation needs a demonstrated edge over equal weights.

### L35 — The trend is your friend: time-series momentum across equity and commodity markets (Georgopoulou, Wang, *Review of Finance* 2017) [FT-a]
* **Question.** Is time-series momentum present across conventional asset classes outside the original futures sample, and does it differ between developed and emerging markets?
* **Markets/period.** All examined conventional asset classes, 1969–2015 (the authors' abstract; instrument counts not extracted).
* **Effect.** Significant and robust time-series momentum in every class examined. Duration and magnitude differ between developed and emerging markets, but the difference disappears after controlling for the currency component. Time-series momentum explains a significant share of international mutual-fund performance, mainly through its long side. The authors argue that central-bank intervention after the financial crisis distorted cross-asset correlations and challenged such portfolios.
* **Costs.** n/r in the passages read; the paper cites Baltas and Kosowski for net-of-cost performance.
* **Independent of?** Overlaps with L01–L03 (extension, not independent replication of method). Authors include a practitioner (SEI Investments).
* **Persistence.** Sample ends 2015; the 2016–2026 period is not covered.
* **Retail feasibility.** Not assessed by the authors.
* **Use here.** Raises existence evidence for equity and commodity trend (R01, R03, R04); does not address net-of-cost retail returns, and a long-side-dominant result is also what a long-bias drifting market would produce [I].

### L36 — On the performance of volatility-managed portfolios (Cederburg, O'Doherty, Wang, Yan, *J. Financial Economics* 2020) [FT-a]
* **Question.** Do volatility-managed portfolios (scale exposure inversely to recent volatility) beat their unmanaged counterparts for a real-time investor?
* **Markets/period.** 103 equity strategies; factor samples begin 1926–1967 and end December 2016 (from the sample table in the paper).
* **Effect.** Volatility-managed portfolios do **not** systematically outperform in direct comparisons. Consistent with Moreira and Muir (2017) they show significantly positive alphas in spanning regressions, but the trading strategies implied by those regressions are not implementable in real time, and reasonable out-of-sample versions generally earn lower certainty-equivalent returns and Sharpe ratios than the unmanaged portfolios. The authors attribute this to structural instability in the underlying spanning regressions.
* **Costs.** n/r in the passages read.
* **Why it matters here.** It is the main contrary study in the register for R41 (volatility-managed portfolios) and a methodological warning for any conditioning rule (R25, R50): a full-sample regression alpha is not a tradable result. It also supports the plan to evaluate R02 only through real-time, point-in-time rules.
* **Limits.** Pro-side study (Moreira–Muir) not read; the contrast is therefore one-sided in this library until it is.

### L37 — A trend factor for the cross-section of cryptocurrency returns (Fieberg, Liedtke, Poddig, Walker, Zaremba, *Journal of Financial and Quantitative Analysis* 60(7), 2025) [FT-a]
* **Question.** Does a machine-learning aggregation of 28 technical indicators (CTREND) predict cross-sectional crypto returns?
* **Markets/period.** More than 3,000 coins, April 2015 to May 2022, weekly rebalanced value-weighted quintile portfolios.
* **Effect.** The authors report a signal that is not subsumed by known crypto factors, is robust across subperiods and market states, persists in big and liquid coins, and survives transaction costs; the high-minus-low quintile earns 3.87% per week in the figure text read (gross presentation not checked); magnitude after costs n/r in the passages read.
* **Method.** Machine-learning (elastic-net type) aggregation; data-mining risk is addressed by the authors' robustness checks, which I did not audit.
* **Limits.** One seven-year sample containing a single large boom–bust cycle; coin universe dominated by illiquid names unless the liquid-coin result is relied on; shorting feasibility and retail access not addressed. Open access (CC BY).
* **Use here.** Moves R35 evidence beyond Liu–Tsyvinski–Wu (L31) in sample length and cost treatment, but remains one research group's result [I].

### L38 — Beat the market: an effective intraday momentum strategy for SPY (Zarattini, Aziz, Barbon, working paper 2024) [FT-a]
* **Question.** Can a rule that opens positions on abnormal intraday demand/supply imbalance, with dynamic trailing stops, profit on SPY?
* **Sample/costs.** 2007 to early 2024; commission USD 0.0035 per share and slippage USD 0.001 per share (the authors' real-account estimate). CFD spreads and financing are not modelled.
* **Effect.** The unlevered base strategy returned 178% in total (6.2% a year, volatility 10.9%, Sharpe 0.61) and **slightly underperformed passive SPY**; the version scaled to a volatility target with leverage up to 4x returned 1,985% (19.6% a year, volatility 14.3%, Sharpe 1.33, maximum drawdown 25%).
* **Independence.** The authors are a commercial research firm, a proprietary trading firm and a trader-education company with a university co-author; no independent replication found.
* **Use here.** It is a *different strategy* from the Gao et al. first-half-hour rule (L23) and cannot be read as post-2013 persistence evidence for it. The headline return comes from leverage and a volatility-target overlay, not from the signal alone, and equity indices have a strong drift in this period [I]. Not equated with achievable retail returns.

### L39 — FCA rules on retail crypto ETNs and derivatives (official FCA statements, retrieved 2026-12-06) [V]
* **Facts.** The FCA lifted its ban on retail access to crypto exchange-traded notes on **8 October 2025** (announced 1 August 2025). Retail access applies only to ETNs listed on the Official List and admitted to trading on a UK recognised investment exchange; they are categorised as Restricted Mass Market Investments, so firms must apply the Consumer Duty and appropriateness requirements; **no FSCS compensation cover**. The **ban on retail cryptoasset derivatives remains in place**. A 2026 FCA handbook notice (Handbook Notice 144) permits certain authorised funds to hold crypto ETNs up to 10% of scheme property from 28 September 2026.
* **Sources.** fca.org.uk press releases "FCA to lift ban on crypto ETNs to support UK growth and competitiveness" and "FCA opens retail access to crypto ETNs", and Handbook Notice 144 (search results on the FCA domain; the page bodies were not read in full).
* **Implication (corrected 2026-12-06).** The ETN route is one of two retail routes: direct spot holdings with FCA-registered firms (under the promotions regime in force since 8 October 2023) also exist and are tracked as R53. Crypto CFDs, spread bets and futures remain unavailable to retail. The absence of shorting and derivatives, not a lack of access, constrains R35/R36 strategies that need shorting or leverage.

### L40 — Intraday time-series momentum: global evidence and links to market characteristics (Li, Sakkas, Urquhart; accepted version retrieved 2026-12-06) [FT-a]
* **Question.** Does the first-half-hour return predict the last half-hour return outside the US?
* **Markets/period.** 16 MSCI developed-market indices, 5 October 2005 to 29 December 2017.
* **Effect.** Positive predictive slope in 12 of 16 markets; positive alphas in 10 of 16 (2.66% a year UK to 7.45% Norway versus always-long); Sharpe above buy-and-hold in 14 of 16 and above always-long in 8 of 16, often not significant; out-of-sample R² positive in only 5 of 16 though the Clark-West test rejects in 10; the US first half-hour predicts other markets; limited global but stronger regional commonality.
* **Costs.** Not the paper's focus; n/r.
* **Replication.** Replicates direction and significance in most markets; not a re-test of the US numbers after 2013.
* **Persistence.** Sample ends 2017.
* **Limits.** Abstract, introduction and results passages read; markets are non-synchronised; commonality means markets are not independent bets (effective sample size in `ALPHA_R20_EFFECTIVE_SAMPLE_SCENARIOS.csv` uses assumed correlations).

### L41 — Volatility-managed portfolios (Moreira, Muir, *Journal of Finance* 2017) [FT-a]
* **Question.** Do portfolios that scale exposure by the inverse of previous-month realised variance earn alpha?
* **Markets/period.** Market, value, momentum, profitability, ROE, investment and betting-against-beta factors, and currency carry; market sample monthly 1926 to 2015.
* **Effect.** For the market portfolio an alpha of 4.9% a year, appraisal ratio 0.33 and a 25% rise in the buy-and-hold Sharpe ratio; the authors claim results hold under realistic costs and leverage limits.
* **Contrast.** L36 finds real-time implementations do not systematically beat unmanaged portfolios; spanning-regression alphas (L41) and direct out-of-sample comparisons (L36) test different things [I]. Unresolved; R41 remains CONTESTED.
* **Limits.** Abstract and introduction read; the cost and out-of-sample sections were found by keyword only.


## 4. Conflicting evidence and what I think explains it
| Topic | Pro | Contra | Likely reasons [I] |
|---|---|---|---|
| Time-series momentum | L01, L02, L03 | L04 | Pooled-regression size distortion; profit from a long bias in drifting markets; different nulls; authors' commercial interests on the pro side; **unresolved until L04 is read in full** |
| Trend after 2009 | L02 (2000–13 net Sharpe 0.62, simulated) | L06 (Sharpe about 0.05–0.1, actual funds) | Simulation versus implemented funds; fees and real costs; period end; instrument sets |
| Equity anomalies | L10, L12, L13 | L11 | Microcap weighting; which predictors are counted; large-cap versus small-cap design |
| Anomaly costs | L14 (survive if designed for low turnover) | L12 citing Chen–Velikov, L17 | Turnover and spread estimates; which anomalies are sampled |
| Pre-FOMC drift | L25 | L26 | Decay after publication; press-conference days; changed Fed communication |
| FX technical rules | L22 (Hsu et al.) | L22 (Neely–Weller intraday) | Daily versus intraday; sample period; whether costs are applied |
| FX liquidity-premium effects | L21 dealer gains | L21 demander net loss | Same pattern, opposite side of the trade |
| Volatility-managed portfolios | L41 Moreira–Muir (spanning-regression alphas; FT-a) | L36 (real-time versions do not systematically beat unmanaged) | In-sample regression alpha versus implementable out-of-sample strategy; structural instability |
| Intraday momentum on the S&P 500 | L23, L24 (gross, multi-market) | L38's own unlevered result: Sharpe 0.61 and slightly below passive SPY, 2007–2024 | Different rules; the levered volatility-targeted variant is a separate claim by commercial authors |
| Crypto cross-section | L31, L37 (positive, costs survived per authors) | None found; sample is short (2014/2015–2022) and one cycle | Absence of contrary studies is partly absence of long samples [I] |

## 5. What the library supports, and what it does not
* **Supported (existence, gross):** multi-market time-series momentum over very long periods (with an unresolved statistical challenge); cross-asset carry; currency momentum and carry (gross); equity anomalies as a class, in decayed and partly cost-eroded form.
* **Supported, then decayed:** pre-FOMC drift; U.S. anomalies after publication; trend in the 2010s (secondary).
* **Mechanism-linked but retail-hostile:** FX fixing returns, short-term reversal, pairs trading, VIX long exposure.
* **Not supported by what I read:** any specific retail net-of-cost edge, in any asset class. The nearest to net support are low-turnover, low-cost ETF-implementable rules whose benefit may be risk reduction, not return.
* **Gaps I could not close:** full text of L04, L05, L08–L10, L13, L22, L26, L33 (paywall or access blocks); net-of-cost numbers in L01, L03, L18, L23, L30, L31; post-2018 evidence for L30–L31; positioning (COT) and macro-regime studies beyond L28; a primary FX order-flow and announcement literature (background knowledge only, not verified). They are listed in the register as unverified [B], never as established.

## 6. Sources I could not obtain, and the precise empirical question each leaves open (management D2)
An unobtained source is **not** evidence that an effect is absent. Each row states what would have to be shown. Registers: `ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv`, column `precise_empirical_question`.
| Source (library ID) | Why unobtained | Question that remains | Register rows |
|---|---|---|---|
| Huang, Li, Wang, Zhou, *Time-series momentum: is it there?* (L04) | Full text blocked (access error); abstract-level only | Is the pooled-regression t-statistic for time-series momentum below bootstrap critical values, and does the strategy resemble a sample-mean strategy, once the full methodology and robustness tables are read? | R01, R03 |
| Asness, Moskowitz, Pedersen (L08) | Paywall | Do value and momentum co-move across eight markets/asset classes after costs and after 2012? | R12 |
| Koijen, Moskowitz, Pedersen, Vrugt (L09) | Paywall | What is the net-of-cost carry return in each asset class, and how large is its crash risk? | R09, R10, R11 |
| Hsu, Taylor, Wang (L22) | Paywall | Do daily FX technical rules survive realistic spreads and publication, given the contrary intraday evidence of Neely and Weller? | R06 |
| Jacobs, Müller (L13), McLean–Pontiff (L10) | Paywall | Which anomalies persist outside the US after publication at costs achievable by a retail investor? | R13, R14 |
| Han, Kang, Ryu (time-series momentum in equity indices) [B: title recalled, not retrieved] | Not retrieved | Does country-index time-series momentum persist after 2010 net of ETF costs? | R03, R04 |
| Moreira, Muir (volatility-managed portfolios) | Retrieved 2026-12-06 as L41 (abstract and introduction read) | Do their spanning-regression results survive the real-time critique of L36? Cost and out-of-sample sections not read in full | R41 |
| COT/positioning studies, FX order-flow studies (Evans–Lyons type) | Not retrieved; an attempted NBER download returned the wrong paper | Does positioning or order flow predict returns at retail-achievable horizons after costs? | R22, R32 |

## 7. Backlog research areas (literature only; no engineering authorised)
| Area | Register row | First questions |
|---|---|---|
| Machine learning and return prediction | R47 | Which published ML signals survive nested out-of-sample evaluation and realistic costs (L37 is one crypto example)? How do authors control multiplicity? |
| Alternative data | R48 | Is any alternative-data source obtainable at retail cost and licence, with documented post-publication value? |
| Cross-market predictive relationships | R49 | Which lead–lag relationships replicate after multiplicity control and publication? |
| Market regime identification | R50 | Can regimes be identified with point-in-time data; how does the instability documented in L36 limit regime-conditioned rules? |
| Multi-strategy portfolio construction | R51 | When do several weak edges combine into a net improvement, given the estimation-error warning of L34? |

## 8. Implementation facts (non-literature), kept apart from the evidence. Prices are indicative, change over time, and conflicts are shown rather than resolved
| Item | Value | Basis | Conflict or caveat |
|---|---|---|---|
| UK income tax on dividends 2026/27 | allowance £500; basic 10.75%, higher 35.75%, additional 39.35% | V: gov.uk "Tax on dividends", retrieved 2026-12-06 | Rates differ from earlier years |
| CGT from 6 April 2026 | 18% (basic-rate band) / 24% above; annual exempt amount £3,000 (individuals) | V: gov.uk CGT rates and allowances pages | The allowances page did not state the tax year beside £3,000; confirm against the HMRC rates table before relying on it |
| ISA allowance 2026/27 | £20,000 across all ISAs | V: gov.uk | |
| Pension annual allowance | £60,000 this tax year | V: gov.uk | Earnings-related relief limit not on the page fetched |
| Corporation tax from 1 April 2026 | 25% main rate (profits over £250,000); 19% small profits rate (under £50,000); marginal relief between | V: gov.uk | |
| Retail crypto | ETNs only, no derivatives | V: L39 | |
| IG UK financing | benchmark rate plus admin fee; an IG worked example uses 3.4% total | S | One source gives an admin fee of 0.8–1.5%, basis unspecified; do not treat as settled |
| IG US 500 CFD minimum spread | about 0.4–0.5 index points | S | Spread is a minimum, not a typical figure; varies by time of day |
| Micro index futures | exchange fee about USD 0.35; E-mini all-in about USD 2.25 per contract | S | Broker commission extra and not verified |
| Databento | from about USD 0.50 per GB (vendor page) versus about USD 2 per GB (third-party comparison) | S | Licence for retained historical use unclear |
| Norgate Data futures | USD 270 a year in one listing versus USD 30 a month in another | S | Official futures page blocked; unresolved |
| Free research data licences (checked 2026-12-06) | See `ALPHA_R02_DATA_READINESS_REPORT.md` §2 | V (official pages) | Several free sources state no licence at all |

## 9. Revision note (2026-12-06)
Added L40 and L41; corrected L23 (net-of-cost result found; persistence note) and L39 (the 'ETN only' implication was wrong: direct spot access also exists, tracked as R53). Not retrieved: the HLWZ follow-up on intraday momentum and Limkriangkrai et al. (publisher pages blocked); the Asia-Pacific 2023 intraday paper is abstract-level only.

## 10. Revision note (2026-12-06, second review)
No new full-entry sources were read this round. Leads added to the register at abstract/search level: Wang and Yan (2021) and DeMiguel, Martin-Utrera and Uppal (2024) (R56, R57); crypto trend and venue-cost sources (R58, R59); IG funding conventions (R60). Publication dates recorded for R20: Gao et al. first draft March 2014, Dec 2015 version, JFE 129(2) August 2018 (DOI 10.1016/j.jfineco.2018.05.009); Li, Sakkas and Urquhart online 21 Jan 2021 (Journal of Financial Markets 57, 100619, 2022); Baltussen et al. online 4 May 2021 (JFE 142(1), 377-403); Zarattini, Aziz and Barbon first version 10 May 2024, version of 3 Feb 2025. Gao Table 1 and Table 4 statistics used in the R20 Stage 0 protocol: whole-sample R-squared 1.6% (crisis 4.1%, excluding crisis 0.8%); timing return 6.67% with Newey-West t 4.36; always-long last half-hour -1.11%.
