# Project Alpha — Parallel Desk Stream Findings (Streams A, C, D, E, F, G, I) and Prioritised Next Actions

2026-12-06. Desk research only: no data downloaded, no backtest, no account, credential or order. Evidence tags as in `ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md` (FT targeted passages, FT-a abstract/intro, AB abstract, S secondary, B background unverified, A assumption, I interpretation, V verified on an official page). Companion files updated in this delivery: the library (L35–L39, §6–§8), the register (52 rows, schema v2), the multi-asset matrix, plus new commercial and capital files. **No stream's outcome is a programme-level verdict**: a stream that fails is concluded and preserved, and the others continue.

**Standing cautions applied throughout.** (1) Returns earned by liquidity providers, institutional funds or leveraged futures portfolios are not equated with retail-achievable returns: each register row now carries `implementer_class_of_evidence`. (2) Correlations and design effects in the matrix are scenarios, not estimates. (3) Sharpe ratios, information ratios and benchmark-relative power are separate quantities (separate matrix columns; separate functions in `portfolio_lab`). (4) Prospective evidence adds implementation and economic information but has statistical limits; it cannot prove a weak edge.

> **Revision 2026-12-06 (second delivery, management directive D5).** Streams C, D, E and F were revised in place after retrieving current official policy rates, the retail financing schedules, UK crypto regulation and the Dec 2026 index levels. Corrections to the first version: (1) **Stream F wrongly said UK retail access to crypto was limited to ETNs; direct spot access through FCA-registered firms exists and is treated separately**; (2) Stream E used an S&P 500 level of 6,500; the 8 Sep 2026 IG page level is about 7,401, which raises the break-even spread in points; (3) Stream D's financing conflict is largely resolved from IG's own charges page; (4) Stream C's Norgate price conflict is resolved. Stream E is now carried by the R20 priority deliverables (`ALPHA_R20_EMPIRICAL_REVIEW.md`, `ALPHA_R20_DATA_AND_EXECUTION_BUSINESS_CASE.md`).

> **Revision 3, 2026-12-06 (directive D6).** Stream D now records IG's published funding conventions, with the conflicts that remain; Stream F adds UK ETN fees, retail venue fees and liquidity indications, market-structure and trend evidence at search level; Stream G adds the post-2020 volatility-management literature leads; Stream E is carried by the R20 documents (`ALPHA_R20_STAGE0_PROTOCOL.md`, `ALPHA_R20_STAGE1_PROCUREMENT_BUSINESS_CASE.md`). Neither R02 nor R20 determines these streams.

---
## Stream A — Literature expansion
**Done.** Added L35 (Georgopoulou–Wang time-series momentum across equity and commodity markets, 1969–2015), L36 (Cederburg et al., volatility-managed portfolios: contrary), L37 (Fieberg et al., crypto trend factor, 3,000+ coins, 2015–2022), L38 (Zarattini–Aziz–Barbon intraday momentum), L39 (FCA crypto ETN rules). Full text was retrieved and targeted passages read for these; all are tagged FT-a because I read abstracts and introductions plus targeted passages for the numbers cited.

**What changed in the evidence.**
* *Contrary evidence found:* L36 (real-time volatility-managed portfolios do not systematically beat unmanaged ones; the paper blames structural instability). R41 was re-graded E1 → E2 and its status set to CONTESTED; the pro-side study (Moreira–Muir) is still unread.
* *Trend existence strengthened, net economics not:* L35 extends time-series momentum to equity and commodity markets 1969–2015, but it overlaps the earlier samples, ends in 2015, and is silent on costs in the passages read.
* *Commercial authorship matters:* L38's unlevered rule had a Sharpe of 0.61 and slightly underperformed passive SPY; the 19.6% a year, Sharpe 1.33 headline uses a volatility-target overlay with leverage up to 4x. It is a different strategy from the Gao et al. rule and does not show persistence of that effect.
* *Not obtainable at full text:* HLWZ (L04), Asness–Moskowitz–Pedersen, Koijen et al., Hsu–Taylor–Wang, McLean–Pontiff, Jacobs–Müller. Per D2 each is now recorded as a **precise empirical question** (library §6) rather than assumed null.
* *Backlog (D2, literature only, no engineering):* machine learning and return prediction (R47), alternative data (R48), cross-market predictive relationships (R49), market regime identification (R50), multi-strategy portfolio construction (R51). New implementation row R52 (UK crypto ETN access).

**Still to do (Stream A):** author-version full text of L04; Moreira–Muir; post-2018 crypto replication; data-snooping literature on calendar effects; trend in the 2010s beyond secondary sources.

* *Revision 2026-12-06 (D5):* Added L40 (Li, Sakkas and Urquhart: intraday time-series momentum in 16 developed markets) and L41 (Moreira and Muir 2017, the pro side of the volatility-management contrast with L36: alpha 4.9% a year for the market portfolio, appraisal ratio 0.33, 25% increase in buy-and-hold Sharpe, monthly data 1926–2015, abstract and introduction read). Corrected L23 (Gao's net-of-cost result was found) and L39 (retail crypto access). Still unresolved: L04 full text, L36–L41 reconciliation of real-time versus in-sample volatility-management claims, and the abstract-only APAC 2023 intraday paper.

---
## Stream C — Multi-asset futures feasibility (not dependent on R02)
**Retail route facts (S unless stated).** Micro index futures carry an exchange fee of about USD 0.35 a contract; an E-mini all-in cost is about USD 2.25 a contract. Futures carry no overnight funding but roll quarterly. **Data (resolved):** Norgate futures history is USD 148.50 for 6 months or USD 270 for 12 months (the "USD 30 a month" figure is not the current price); Databento from USD 0.50/GB on the vendor page against about USD 2/GB in a third-party comparison; retained-historical-use licence terms still unclear. UK futures brokers and whether futures can sit in an ISA or SIPP: **unverified** (not researched this round; do not assume).

**Granularity arithmetic [A; S&P 500 about 7,401 on the 8 Sep 2026 IG page, replacing the earlier 6,500; micro multiplier USD 5 per point [B, to verify]]:** one micro S&P contract is about USD 37,000 of notional. A diversified trend portfolio holding even six such micro contracts is about USD 222,000 notional, so at capital below roughly £50,000 the futures route forces leverage or a handful of positions that fall well short of the 20–60 market diversification on which the published evidence rests. This is arithmetic from assumptions, not a finding about returns.

**Statistical position.** With an assumed effective 3.8–8.7 independent bets across 60 markets (a **scenario**, from the matrix), prospective proof remains infeasible: a benchmark-relative information ratio of 0.3 needs about 70 years for 80% power.

**Finding.** Existence evidence is the strongest in the library (L01–L03, L35) but it is gross, institutional and statistically contested (L04, abstract-level). Net retail feasibility is **unestablished, not rejected**. Independent of R02 (D5). Precise question: *after costs and for instruments a UK retail account can hold, does diversified multi-asset trend retain a positive risk-adjusted return since 2009, and does the L04 critique survive full-text reading?*

**Next (no purchase):** read L04; verify UK futures brokers, minimum contract sizes, and ISA/SIPP eligibility; write a D6 business case only if an independent reason justifies futures data (template below).

---
## Stream D — FX carry and currency momentum economics
**Published evidence.** Carry and currency momentum earn significant gross returns in the studies read (L18, L19, L20), with large drawdown and crash risk (L19) and costs that are significant for momentum (L18).

**Current official policy rates (retrieved 2026-12-06; policy rates are proxies, not executable financing).**
| Currency | Rate | Effective / decision | Basis |
|---|---|---|---|
| USD | 3.75%–4.00% target range (midpoint 3.875%) | 17 Sep 2026 | Federal Reserve page [V] |
| EUR | 2.50% deposit facility | 16 Sep 2026 | ECB page [V] |
| GBP | 4.00% Bank Rate | 5 Nov 2026 | Bank of England page [V] |
| JPY | about 1.25% call-rate target | 18 Sep 2026 | BoJ statement via search result [S] |
| CHF | 0% | 24 Sep 2026 | SNB assessment via search result [S] |
| CAD | 2.50% | 28 Oct 2026 | Bank of Canada page [V] |
| AUD | 4.85% | 4 Nov 2026 | RBA page [V] |
| NOK | 4.5% | page dated 5 Nov 2026; change date not stated | Norges Bank page [V], date unclear |
| NZD | 2.75% | October 2026 (held) | search result [S]; December decision pending |
| SEK | 2.0% | from 11 Nov 2026 | search result of a press-release excerpt [S]; confirm on riksbank.se |

**Executable financing differs from the policy rate.** A retail FX CFD does not pay the policy-rate differential. IG's overnight charge is a tom-next (interbank) rate for each currency plus or minus a value-date adjustment, then an admin fee: **1% for FX CFDs and 1.5% for FX spread bets** on IG's own charges page [S]; an older 0.8% article is superseded or contested. Index CFDs carry 3% (CFD) and 3.4% (spread bet). Whether the interbank leg tracks the policy rate closely, and how the provider converts it for each pair, was **not verified**; the next table is therefore a ceiling, not a forecast.

**Policy-rate differential less 1% CFD admin fee, before spread, long the higher-yielding currency (illustrative, proxy rates):**
| Pair | Differential % | After 1% fee % |
|---|---|---|
| AUD/CHF | 4.85 | 3.85 |
| NOK/CHF | 4.50 | 3.50 |
| GBP/CHF | 4.00 | 3.00 |
| USD/CHF | 3.88 | 2.88 |
| AUD/JPY | 3.60 | 2.60 |
| NOK/JPY | 3.25 | 2.25 |
| GBP/JPY | 2.75 | 1.75 |
| NZD/CHF | 2.75 | 1.75 |
| USD/JPY | 2.62 | 1.62 |
| CAD/CHF, EUR/CHF | 2.50 | 1.50 |
| SEK/CHF | 2.00 | 1.00 |
| NZD/JPY | 1.50 | 0.50 |
| CAD/JPY, EUR/JPY | 1.25 | 0.25 |
| SEK/JPY | 0.75 | −0.25 |
The short leg here is a funding currency (CHF, JPY), which is exactly where carry-crash risk concentrates (L19). The fee consumes roughly 1 percentage point of a 0.75–4.85 point gross differential: material for low-differential pairs, a fraction of the carry on the widest. The table says nothing about FX moves, spreads or drawdown, which dominate carry returns.

**Executable financing conventions recorded from IG's public pages (D6; undated pages and some conflict; the platform's live swap table is the authority and was not accessible).**
| Item | Finding | Confidence |
|---|---|---|
| Daily charge time | Funding is applied to positions open at 22:00 London time | IG pages [S] |
| Formula | tom-next rate plus or minus an IG admin value; the platform shows two tom-next figures, the first for longs and the second for shorts; one IG guide states long = tom-next + admin value, short = tom-next − admin value (direction-specific adjustment; the sign convention of the quoted tom-next is not explicit) | [S], ambiguous |
| Admin fee | 1% on IG's FX CFD charges page; 1.5% on pages for spread bets and in an IG example; the two are probably product-specific and a separate older figure of 0.8% is superseded or contested | [S], partly conflicting |
| Day count | admin value = contract value × fee ÷ 360 in IG's EUR/USD example; a separate IG page says a 365 divisor applies to GBP-denominated markets (indices and shares) and 360 to others; the tom-next leg's convention is not stated | [S], partial |
| Weekend and settlement | IG's rollover calendar says Wednesday carries three days of funding (covering Friday to Sunday, T+2 settlement) and Friday shows one; another IG page says Wednesday triples the tom-next leg with one day of admin fee, and a third says Friday carries three days of admin charge; some pairs show 4 on certain days and holidays shift counts | [S], conflicting |
| Spread (IG UK spread-bet pages, undated) | AUD/JPY minimum 1.3 pips, average about 1.8 to 2.2; GBP/JPY minimum 2.5, average about 3.2 to 3.9; USD/CHF minimum 1.5, average about 2.0 to 2.2; AUD/CHF only an Irish page (minimum 2.0, average about 3.0 to 3.4); margins 5% (AUD/JPY) and 3.33% (GBP/JPY, USD/CHF) | [S], undated |
Implications: a one-way spread of a few pips is on the order of 2bp of notional, small against 1–5 point annual differentials but not against turnover; the admin fee is paid on every day a position is held, so the net carry for a long high-yielder is the tom-next differential less the fee; the direction-specific sign for the reverse position could not be confirmed. The Wednesday multiplier moves weekend accrual to Wednesday and should not change the annual cost. **I could not verify the tom-next rate itself**: it is a provider-set figure visible only on the platform, so the carry table above remains a ceiling based on policy-rate proxies. **Status:** executable financing is verified as far as public pages permit; the remaining unknown is the platform's tom-next figure and its relation to the policy-rate differential.
**Finding.** The financing hurdle is now estimable and several pair-directions clear it on proxy rates; whether the carry survives crash risk and spread is untested. **Status: open.** Precise question: *do the widest-differential pair-directions earn net of the admin fee and spread across 2009–2026, and how severe are their drawdowns?* The ISA/SIPP wrappers probably do not permit FX CFDs [UNVERIFIED], so the wrapper question matters here.
**Next:** retrieve the provider's tom-next convention for one pair; read L18's cost section against retail spreads; no data purchase proposed.

---
## Stream E — Intraday index momentum economics (now priority stream R20; see the R20 documents)
**Revised arithmetic (gross edge from L23; IG UK average spreads 8 Sep 2026 [S]; index levels from the same pages).**
| Quantity | Value |
|---|---|
| Published sign-timing edge, S&P 500 ETF 1993–2013, gross | 6.67% a year, about 2.65 bp a day over 252 days |
| Published edge after transaction costs, 2001–2013 (Gao, section 5.2) | 4.46% a year (2.47 points lower) with ETF spread near 1.2 bp after 2005; no closing-auction spread |
| In index points at about 7,401 | about 1.96 points a day |
| IG US 500 average spread [S] | 0.4 points ≈ 0.54 bp of level |
| Cost-to-edge ratio at the average spread | about 0.20 |
| **Break-even spread (edge fully absorbed)** | **about 1.96 points, about 4.9 times the average quoted spread** |
Correction: the first version used an index level of 6,500, which understated the point value of the edge and the break-even spread (1.7 points). Other markets (cost-to-edge at the full edge: Germany 40 0.21, FTSE 100 0.35, Australia 200 0.42, Japan 225 0.44, HS50 1.33) are in `ALPHA_R20_FEASIBILITY_ARITHMETIC.csv`. Overnight financing does not apply to the intended same-day hold; verify at the provider. The effect is linked to option market-maker gamma hedging (L24).
**Cautions.** The spreads are averages, not the last-half-hour distribution; the retail trader cannot use the closing-auction price Gao et al. used. Persistence after 2013 for the original rule is unverified (Li et al. extend to 2017 in 16 developed markets; Baltussen et al. to 2020 with a different predictor). L38's unlevered rule is a different strategy (Sharpe 0.61).
**Finding.** At the average spread the gross edge is not consumed in the US and German markets; at a halved edge net economics are marginal (US 500 net Sharpe about 0.32) and at a quarter they vanish. **Status: open (FEASIBILITY, priority).** Decisive facts: post-2013 persistence, and the realised retail spread in the last half-hour. A staged paid-data case is in `ALPHA_R20_DATA_AND_EXECUTION_BUSINESS_CASE.md`.

---
## Stream F — Crypto
**Correction.** The first version said UK retail access was limited to ETNs. That was wrong. Two retail routes exist and are assessed separately:
* **Direct spot cryptoassets** through firms registered with the FCA for money-laundering purposes (and authorised firms), under the **financial-promotions regime in force since 8 October 2023**: a 24-hour cooling-off before a first-time investor sees a firm's promotion, appropriateness tests (a firm must not let a customer proceed if the test is failed), client categorisation (a restricted-investor route limits high-risk investments to 10% of net assets) and risk warnings [S, FCA statements via search results; not read on the FCA pages in full]. Venue-specific restrictions (which coins, whether staking or margin is offered, withdrawal rules) were **not verified**. No FSCS cover [V, from the ETN pages; applies to cryptoassets generally, not confirmed for each venue].
* **Qualifying ETNs** listed on a UK recognised investment exchange, open to retail since **8 October 2025** [V, FCA]: restricted mass-market investments with appropriateness tests. **Retail crypto derivatives (CFDs, spread bets, futures) remain banned** [V].
* **Regime timeline [S, search results; FCA sources said to be consistent]:** final rules published 30 June 2026 (PS26/9 to PS26/12 and others); authorisation gateway opened 30 September 2026 and closes 28 February 2027 for firms wanting the saving provision; the full regime commences 25 October 2027. A 2026 handbook notice lets certain authorised funds hold qualifying ETNs up to 10% of scheme property from 28 September 2026 [V].
* **Tax and wrappers [S].** Capital gains matching follows same-day, 30-day and Section 104 pool rules (HMRC Cryptoassets Manual); the annual exempt amount was not confirmed in this round. From 6 April 2026 crypto ETNs are reported to be reclassified as qualifying investments within the Innovative Finance ISA, with unresolved questions about existing stocks-and-shares ISA holdings; I could not confirm the position after April 2026. Do not assume ISA eligibility.

**Evidence.** Cross-sectional factors (L31: 1,707 coins, 2014–2018; L37: 3,000+ coins, 2015–2022, authors report cost survival and persistence in liquid coins) and Bitcoin momentum (L30). All samples are short and contain one or two boom–bust cycles; small illiquid coins drive cross-sectional counts.
**UK retail crypto: ETN products, venues and liquidity (search results; fees change often and several pages are affiliate-driven; confirm on issuer and exchange pages before use).**
* *ETN/ETP ongoing charges [S]:* WisdomTree Physical Bitcoin 0.15%; BlackRock iShares Bitcoin ETP 0.15% to 1 January 2026 then 0.25%; Bitwise Core Bitcoin 0.05% to 31 March 2026 then 0.10% (Physical Bitcoin 2.00%); 21Shares Bitcoin Gold 0.65% (some bitcoin-only products 0.1%); Fidelity Physical Bitcoin 0.35% (professional investors at listing). No 2026 charges found for CoinShares or VanEck. ETNs are listed on the London Stock Exchange and traded in USD and GBP lines.
* *Spot venues [S]:* Kraken (Payward Limited, FCA-registered, FRN 928768) maker 0 to 0.26% and taker 0.08% to 0.40% on pro tiers depending on the source, and a 1% instant buy fee; Coinbase's UK arm shows maker 0.25% to 0.40% and taker 0.50% to 0.60% on advanced tiers and a simple-buy spread of up to 3.99%. A comparison site found about GBP 246,000 of bitcoin bids and offers within 0.1% of mid on Kraken against GBP 185,000 on Coinbase (single sample, affiliate-funded). Registration status of Coinbase is contested among sources.
* *Cost comparison for a long/flat Bitcoin rule* [I, from the above]: an ETN at 0.15%–0.25% a year plus the LSE spread is cheap to hold but unavailable in a stocks-and-shares ISA after 6 April 2026 (innovative finance ISA route, position unresolved); spot trades pay 0.1%–0.5% a trade plus spread, so a rule that trades a few times a year costs under 1% a year on that basis. A turnover-heavy rule is much worse.
* *Evidence leads at search level (not read):* time-series momentum in crypto is reported as stronger than cross-sectional momentum, with profits concentrated in bull markets (Han, Kang and Ryu); a preprint on bitcoin trend following reports good walk-forward results but no stable Sharpe when parameters are trained on one year and tested on the next; CTREND (JFQA, L37) aggregates price and volume across horizons; an adaptive trend preprint reports a Sharpe of 2.41 over 36 months of 2022–2024 (single-author preprint, treat with caution). Liquidity, market-structure and cross-market (equity, gold) spillover evidence was not found in this round.
**Finding.** Long-short cross-sectional strategies need shorting and many-coin portfolios, which neither retail route offers. A long/flat time-series trend rule on Bitcoin (or other liquid coins) is accessible both through spot and through ETNs, with different costs (exchange spread and fees versus ETN fee and tracking), custody and tax and regulatory treatments, none of which is yet quantified. **Status: open at literature level; implementation rows R52 (ETN) and R53 (direct spot).** Precise question: *does a long/flat Bitcoin trend rule beat buy-and-hold on drawdown and net return across cycles after 2018, and does the best retail route (spot or ETN) preserve it after real fees, spreads and tax?* Next: verify one FCA-registered venue's fee schedule and coin list, list UK-listed crypto ETNs and fees, confirm ISA position.

---
## Stream G — Volatility and derivatives
* **Variance risk premium via covered calls (L32):** BXM excess return 4.4%, Sharpe 0.33 versus 0.29 for the S&P 500, 1986–2013; the 0.04 difference has no stated standard error; the strategy is long equity plus short volatility. Index-level evidence; **UK retail options access, costs and tax are unverified.**
* **Long VIX exchange-traded products (L33):** poor economic value; **rejected on cost** and preserved.
* **Volatility-managed portfolios (L36):** contrary evidence; CONTESTED.
**Finding.** No retail-ready net edge is evidenced. Precise questions: *can a UK retail account earn the variance risk premium after option costs and tax without a tail-loss profile worse than the equity risk it replaces?* and *do volatility-managed portfolios beat unmanaged ones in a UK ETF implementation once instability is controlled?* Next: verify retail options access and tax; read Moreira–Muir.


**Revision 3 (D6).** Post-2020 leads on volatility management, all at search level: Wang and Yan (2021) report that scaling by downside volatility does better than scaling by total volatility in out-of-sample real-time trading, against L36's negative result; DeMiguel, Martin-Utrera and Uppal (Journal of Finance 2024) argue a conditional multifactor portfolio outperforms its unconditional counterpart out of sample and net of costs. No published Moreira–Muir rebuttal was found. These are registered as R56 and R57; L36 and L41 remain unreconciled. Futures remain Stream C (independent of R02 and R20): next steps unchanged (read L04; verify UK futures brokers, contract sizes and ISA/SIPP eligibility).

---
## Stream I — Observer V3 evidence requirements (documentation only; no implementation)
Coordination: the Observer architecture is the subject of an independent assessment that I have not seen; `ALPHA_OBSERVER_INTERFACE_REQUIREMENTS.md` (Gate F) already defines an FX signal/outcome record, with every Observer capability marked UNKNOWN. This section adds what **non-FX, portfolio-level and economic** research would need; nothing is assumed about what Observer supports.

| Layer | Purpose | Evidence required (Alpha-driven) | Needed by |
|---|---|---|---|
| **Portfolio tracking** | Compare realised with simulated portfolio value | Daily holdings and cash, NAV, cash flows, benchmark series (matched passive, reference), fees charged, FX rate used, corporate actions | R02 shadow tracking |
| **Trade lifecycle measurement** | Decision-to-fill friction | Decision instant and price, order instant, fill instant and price, partial fills, rejections, delay in minutes or days | R02, R20 |
| **Raw market observation** | Cost environment independent of any trade | Timestamped bid/ask snapshots at fixed times (including the final half-hour), spread distribution by time of day, financing-rate schedule, instrument list changes | R20, FX carry |
| **Execution evidence** | Verify what really happened | Broker confirmations or contract notes, platform fee statements, tax vouchers, wrapper/eligibility confirmations | all live or shadow-live work |
| **Research-specific measurements** | Strategy-defined outcomes | R02: monthly signal log with input digests, implementation shortfall against the simulated overlay, tracking error against the shadow matched passive. R20: first-half and last-half-hour returns, closing-window spread. Carry: financing statement per position | per register row |

**Principles.** Observation and measurement are separate from strategy code; every record carries the specification hash; prospective evidence checks *implementation and cost*, and adds only limited economic information. Whether Observer V3 supports each layer is UNKNOWN until its measurement contract is supplied.

---
## D6 business-case template (for any paid data or futures access; none proposed today)
| Field | Content |
|---|---|
| Exact research requirement | Which question, which series, which minimum experiment |
| Free alternatives considered | What was checked and why insufficient |
| Data quality and licence | Point-in-time properties; permitted use; retention and derived-data terms; redistribution |
| One-off and recurring costs | Quoted price with date and conflicts shown |
| Expected research value | Which register row and gate decision it can change; probability it changes it [A] |
| Minimum experiment enabled | Smallest paid purchase that answers the question |
| Decision criteria | Pre-stated: what result would stop spend |
| Approval | Explicit management approval before any purchase or account opening |

---
## Prioritised next research actions (revised 2026-12-06)
1. **R02: management approval of the V2 specification, engineering controls and exact sources** (`ALPHA_R02_DECISION_REGISTER.md`). R02 is stopped before data acquisition and execution until then.
2. **R20 (priority):** management decision on the Stage 0 protocol and a named Stage 1 data purchase (`ALPHA_R20_DATA_AND_EXECUTION_BUSINESS_CASE.md`). Independent of R02.
3. **Stream C (independent of R02):** read L04; verify UK futures brokers, minimum contract sizes and ISA/SIPP eligibility; no data purchase.
4. **Stream D:** verify one provider's tom-next convention; read L18's cost section; consider whether the widest-differential pair-directions justify any data study (free data only).
5. **Stream F:** verify one FCA-registered venue's fee and coin list, list UK crypto ETNs and fees, confirm ISA position and the annual exempt amount.
6. **Stream A:** author-version full text of L04; reconcile L36 and L41; post-2018 crypto replication; calendar-anomaly data-snooping literature; the unresolved HLWZ and Limkriangkrai sources.
7. **Stream G:** verify retail options access and tax.
8. **Specialist review requests** (legal/tax): data licences where none is stated (drafts in `ALPHA_R02_LICENCE_ASSESSMENT.md`); whether any pathway-B product is regulated; tax treatment of CFD, spread-bet and futures gains; ISA/SIPP instrument eligibility.
9. **Capital (D6):** all seven scenarios and four wrappers are retained; management has made no capital or wrapper choice, and none is assumed.

## Limits
Prices are indicative and conflict between sources; several UK retail facts (CFD tax treatment, ISA/SIPP eligibility of derivatives, platform fee schedules, executable financing conventions) are not verified. Policy rates for JPY, CHF, NZD and SEK came from search results rather than the central bank's own page, and NOK's change date was not stated. IG spreads are average figures, not by session or at the last half-hour. The break-even spreads use index levels from 8 September 2026 pages. No effect described here has been tested by me.
