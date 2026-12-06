# R20 Empirical Review: Market Intraday Momentum

Date: 2026-12-06. Priority research stream (management directive D4). Literature and arithmetic only: no data purchased, no backtest, no optimisation, no operational strategy, no Observer change. Evidence tags as in `ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md` (FT = full text with targeted passages read; FT-a = abstract and introduction; AB = abstract or search summary only; S = secondary; B = background belief; A = assumption; I = my interpretation). Papers were read from copies kept outside the repository.

## 1. The original signal, preserved
Gao, Han, Li and Zhou (JFE 2018) [FT] study the S&P 500 ETF (SPY) from 1 February 1993 to 31 December 2013. Day t is split into thirteen half-hours. r1 is the return from the previous day's close to the first half-hour (10:00 ET): it **includes the overnight return**. r12 is the return of the twelfth half-hour (15:00 to 15:30 ET) and r13 the last half-hour (15:30 to 16:00 ET). Predictive regressions use r1, r12 or both to forecast r13. The timing strategy goes long the last half-hour if r1 > 0 and short if r1 < 0, and is flat after the close. Any later study that measures the "first" half-hour from the open (excluding the overnight gap) tests a different signal and must not be called a replication.

## 2. Evidence by question
| Question | Evidence | Tag | What it does and does not show |
|---|---|---|---|
| The original effect | Predictive R² 1.6% (r1) and 2.6% (r1 + r12); out-of-sample R² 1.2% and 1.8%; sign-timing return 6.67% a year, standard deviation 6.19%, Sharpe 1.08 versus 0.29 for buy-and-hold; stronger with volatility, volume, recessions and news days; significant in all 11 ETFs tested | FT | Gross, in-sample for the strategy figure, one researcher team, one asset and period. The r1 effect is significant with or without the 2007–09 crisis; the r12 effect largely comes from the crisis |
| Later replication, other markets | Li, Sakkas and Urquhart (global intraday time-series momentum) [FT-a]: 16 developed markets, 5 October 2005 to 29 December 2017; first half-hour predicts last half-hour in 12 of 16 markets; positive Sharpe-ratio advantage over buy-and-hold in 14 of 16 and over always-long in 8 of 16, often not significant; alphas positive and significant in 10 of 16 (2.66% UK to 7.45% Norway); out-of-sample R² positive in only 5 of 16 markets (Clark–West test rejects in 10); the US first half-hour predicts other markets; regional commonality, limited global commonality | FT-a | Replicates direction across markets but the economics are weaker and uneven than the US headline, correlation across markets is large (section 5), and costs were not the focus |
| Replication, different predictor | Baltussen, Da, Lammers and Martens (JFE 2021) [FT]: more than 60 futures, 1974 to 2020; the **last 30 minutes** are predicted by the return from the previous close to the start of the last 30 minutes (not Gao's first half-hour); present in 1974–1999 and 2000–2020 subsamples; reverts over following days; attributed to gamma-hedging demand | FT | Strong support for the *phenomenon* with a related signal; it does not validate Gao's rule on later data. Transaction costs explicitly not considered; the authors state a positive net Sharpe in S&P 500 futures at a one-tick cost (figure n/r here) |
| Asia-Pacific evidence | "Market Intraday Momentum: APAC Evidence" (2023) [AB]: the paper could not be retrieved (publisher blocked automated access) | AB | Not evaluated; the Asian row of the business case rests on Li et al. and the arithmetic, not on this paper |
| Post-publication persistence of the original rule | Gao sample ends 2013; Li ends 2017; Baltussen ends 2020 (different predictor). I found no study that re-tests the original Gao rule with the overnight-inclusive r1 after 2017 | FT / n/r | **Unknown.** Publication-decay studies of other anomalies (see the library) imply a haircut but not its size. The edge haircut scenarios in the arithmetic (full, 50%, 25%) bracket this unknown |
| Alternative definitions | r12 (Gao), previous-close-to-last-30-minutes (Baltussen), stop-and-scale rule on SPY (Zarattini, Aziz and Barbon 2024 [FT-a]: unlevered Sharpe 0.61, slightly below passive; headline return from leverage and a volatility target, commercial authors) | FT / FT-a | Different signals; none is evidence for persistence of the original |
| Gross versus net | Gao, section 5.2 [FT]: after decimalisation (from July 2001), using the TAQ ask (bid) at 15:30 and no spread at the closing print, the first-half-hour timing strategy's mean return falls by 2.47 percentage points to 4.46% a year (standard deviation unchanged 6.10%); the combined predictor falls 1.22 points to 4.30%; the proportional ETF spread stabilised near 1.2 basis points after 2005 | FT | Net remains positive for an institution trading the ETF with a close-auction exit; it is a single-sided quote cost, no commission, impact, financing or capacity; no latency issue because the signal is known about five and a half hours before entry |
| Institutional versus retail | Baltussen: futures traders at one tick still earn a positive net Sharpe; Gao: ETF trading with spread near 1.2bp. For a UK retail index-CFD account the arithmetic (section 3) charges the quoted spread once per day | FT / A | A retail account cannot use the closing auction price and pays overnight financing only if held past the broker cut-off; see the business case |

Mechanism claims (informed trading; hedging demand of option market makers and leveraged ETFs) are the authors' explanations. Gamma-hedging demand can change with options market structure over time [I], which is a reason persistence cannot be assumed.

## 3. Economics: what the arithmetic says (`ALPHA_R20_FEASIBILITY_ARITHMETIC.csv`)
Edge scenario: the Gao gross 6.67% a year over 252 days is 2.647 basis points per day (bp/day), daily standard deviation 39.0bp. Retail cost is one quoted spread per day, from IG UK average spreads on 8 September 2026 (IG average spreads in points; the pages show averages, not a distribution by session or at the last half-hour).

| Market | Spread (bp of level) | Cost-to-edge at full edge | Net Sharpe, full / 50% / 25% edge | Break-even spread (points) at full edge |
|---|---|---|---|---|
| US 500 | 0.54 | 0.20 | 0.86 / 0.32 / 0.05 | 1.96 |
| Germany 40 | 0.54 | 0.21 | 0.86 / 0.32 / 0.05 | 6.83 |
| FTSE 100 | 0.92 | 0.35 | 0.71 / 0.17 / −0.10 | 2.89 |
| Japan 225 | 1.15 | 0.44 | 0.61 / 0.07 / −0.20 | 16.05 |
| Australia 200 | 1.10 | 0.42 | 0.63 / 0.09 / −0.18 | 2.40 |
| Hong Kong HS50 | 3.53 | 1.33 | −0.36 / −0.90 / −1.17 | 6.00 |

Reading: net economics are dominated by whether the 6.67% survives, not by cost, in the US and German markets; the HS50 is excluded by cost at any edge; Japan, FTSE and Australia need most of the edge to remain. These Sharpe values come from a scenario edge and exclude financing, commissions, slippage and the fact that the Gao 6.67% is the in-sample, highest-quality US case. They are not performance estimates.

## 4. Statistical power to learn about persistence (normal approximation [A])
Probability a single market's strategy Sharpe test (one-sided 5%) detects its Sharpe over a post-publication window:
| Scenario | 8 years | 13 years (2014–2026) | 16 years |
|---|---|---|---|
| Gross Sharpe 1.08 (original) | 0.92 | 0.99 | 1.00 |
| Gross at 50% of original | 0.45 | 0.62 | 0.70 |
| Gross at 25% of original | 0.19 | 0.25 | 0.29 |
| Net US 500 at full edge (0.86) | 0.78 | 0.93 | 0.96 |
| Net US 500 at 50% edge (0.32) | 0.23 | 0.31 | 0.36 |

A historical persistence study of the *gross* effect is informative (a halved edge is detected about six times in ten over 13 years); a test of the *net* retail strategy at a halved edge is not (31%). A prospective Observer-style record could not resolve a halved net edge in any practical horizon (about 61 years for 80% power for one US market).

## 5. Dependence across markets (`ALPHA_R20_EFFECTIVE_SAMPLE_SCENARIOS.csv`)
The 11 US ETFs in Gao are highly correlated and are close to one bet. Li et al. report limited global but stronger regional commonality and a US-leads-others effect, so non-US markets are not independent bets either. The correlations of daily strategy returns are not measured by me; the scenarios use ρ = 0.1 to 0.5 as assumptions [A]. Six markets at ρ = 0.1 give about 4.0 effective markets and 17.2 years for 80% power at a per-market net Sharpe of 0.3 (6.2 years at 0.5); at ρ = 0.3, 2.4 effective markets and 28.6 years (10.3 at 0.5). Pooling therefore helps but does not rescue a small net edge.

## 6. What this establishes, and what it does not
Established [FT, FT-a]: a gross predictive relation that is well documented for 1993–2013 in the US, replicated in direction in 12 of 16 developed markets to 2017, and supported by a related futures predictor to 2020. Not established: that the original overnight-inclusive first-half-hour rule persists after 2017; that net retail returns are positive; that the effect is more than a few independent bets; that it is robust outside the crisis windows. All published tests used non-retail execution assumptions. The programme's honest position is a high-value open empirical question with a cheap first test (section 7 of the business case).

## 7. Library and register links
New library entries L40 (Li, Sakkas and Urquhart) and L41 (Moreira and Muir, the pro side of the volatility-management contrast) and the L23 correction (Gao's net-of-cost result, previously recorded as "n/r") are applied in `ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md`; the register change log records the R20 priority elevation and sub-rows R54 and R55. Not retrieved and therefore not added: the follow-up referred to in my notes as HLWZ and the Limkriangkrai et al. paper (publisher and mirror pages blocked automated access); they remain gap questions in the library section 6. The Asia-Pacific 2023 paper is abstract-level only.
