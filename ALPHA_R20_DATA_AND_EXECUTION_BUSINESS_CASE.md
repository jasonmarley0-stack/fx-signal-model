# R20 Data and Execution Feasibility Business Case: Market Intraday Momentum

Date: 2026-12-06. Prepared for management decision. This is a research-feasibility and data-procurement case. It is **not** a trading strategy, backtest or optimisation, and nothing here authorises a purchase, an account, a credential, an order or any Observer change. Companion files: `ALPHA_R20_EMPIRICAL_REVIEW.md`, `ALPHA_R20_FEASIBILITY_ARITHMETIC.csv`, `ALPHA_R20_EFFECTIVE_SAMPLE_SCENARIOS.csv`. Prices and spreads are indicative, as read on public pages in December 2026, and change.

## 1. Decision requested
Whether to fund a **staged** paid-data study whose first stage reproduces the original Gao et al. effect and measures its post-2013 persistence on US index data (a behavioural question), with finer quote data bought only if Stage 1 passes. Nothing is bought until management approves a named vendor, file list and price.

## 2. Why this question is worth paying for
* The effect is well documented in 1993–2013 US data and in 12 of 16 developed markets to 2017; the related futures effect is documented to 2020 (review sections 2 and 6).
* Whether the *original rule* persists after 2017 is unknown; it is a cheap, decisive, falsifiable question.
* One trade a day gives about 250 observations a year, so history answers in a year of data what a prospective record would need decades to answer (review section 4).
* The effect is gross; net retail viability depends on a size of edge the history can partly pin down. At a halved edge the US 500 net Sharpe is about 0.32; at a quarter it is about 0.05. Stage 1 is what tells us which world we are in.
* Downside is bounded: a staged purchase of data in the low hundreds of dollars (section 5) against a result that can end the stream.

## 3. Minimum dataset to reproduce the original effect and test persistence
Per US trading day: five prices, all in exchange-local time with the exchange calendar: the previous regular-session close, the price at 10:00 ET, at 15:00 ET, at 15:30 ET, and the 16:00 ET regular-session close. That reconstructs r1 (overnight plus first half-hour), r12 and r13 exactly as defined by Gao et al.
* **Are timestamped 30-minute bars enough for the initial behavioural study? Yes, with conditions:** bars must be aligned to 09:30–10:00 … 15:30–16:00 ET, carry the correct last price in each bar, mark the 13:00 early-close days (13 or fewer bars; those days are excluded or handled by a stated rule fixed before data are read), and include a previous-day regular-session close. The 16:00 value must be the official close, not the last trade in a bar, or the last half-hour return is contaminated by the closing auction.
* **They are not enough for execution analysis**, which needs bid and ask quotes at about 15:30 and at the close, to measure the spread actually paid, slippage, and fill feasibility. That is a separate, later purchase.
* **Instrument choice:** a cash index or SPY gives the original definition; index futures (ES) give a different overnight and close structure (futures trade nearly 24 hours; "previous close" must be defined as the 16:00 ET cash close, and the Baltussen predictor is closer to futures). The retail CFD's underlying price is a derived quote and cannot be reproduced from exchange data. Stage 1 therefore tests the *phenomenon*, not the CFD. Both choices must be fixed before reading data.
* **Data hazards to specify in advance:** half-days and holidays, daylight-saving transitions across markets, ETF versus index versus futures hours, corporate-action adjustments (not relevant for index levels, relevant for SPY dividends in overnight returns), bad ticks, missing bars (rule: delete the day, never impute), survivorship of vendor files, and look-ahead from bar-labelling conventions (label by bar start or end must be verified on a known day).

## 4. Market assessment (US, Europe, Asia-Pacific)
Spreads are IG UK average figures in points on 8 September 2026 [S]; the pages show averages, not the spread at the last half-hour. Margins are IG UK retail margins [S]. Hours are London local unless noted.
| Market | Session (London) | Avg spread (points / bp of level) | Retail margin | Cost-to-edge at full edge | Role in the case |
|---|---|---|---|---|---|
| US 500 | 14:30–21:00; last half-hour 20:30–21:00 | 0.4 / 0.54 | 5% | 0.20 | Primary: original evidence, lowest cost, deepest data |
| Germany 40 | 08:00–16:30; last half-hour 16:00–16:30 | 1.4 / 0.54 | 5% | 0.21 | Primary European candidate; US-leads-Europe link in Li et al. may reduce independence |
| FTSE 100 | 08:00–16:30 | 1.0 / 0.92 | 5% | 0.35 | Secondary: feasible only if most of the edge persists |
| Japan 225 | spread table spans 00:30–21:15 (wide wording; Tokyo close not isolated) | 7.0 / 1.15 | 5% | 0.44 | Secondary: spread and session need checking |
| Australia 200 | 10:00–16:00 Sydney | 1.0 / 1.10 | not found | 0.42 | Secondary: margin not verified |
| Hong Kong HS50 | spread page label 09:15–18:59 (GMT label unclear; HK close 16:00 HKT) | 8.0 / 3.53 | 10% | 1.33 | Excluded on cost at any edge in the scenarios |

* **Execution constraints.** The retail broker's index price is a derived quote that may be set from futures outside cash hours; the last half-hour spread may differ from the average; the entry is at about 15:30 local-equivalent and the exit at or just before the close, so the closing-auction price used by Gao et al. is not available to the retail trader (the retail exit is a quote near the close). Verification needed: IG's exact closing time and any widening or dealing restrictions in the last minutes, the price used for the daily-funded DFB expiry, and overnight funding after 22:00 London on positions not closed (the intended trade is flat overnight).
* **Commission.** Index CFDs and spread bets at IG are normally quoted with the spread only [B]; I did not verify commissions on a share or ETF route, nor on futures brokers. Unverified.
* **Slippage.** Not measurable from public pages. The business case treats it as zero in the arithmetic and lists it as a Stage 3 quantity.
* **Instrument granularity.** IG's help pages (retrieved December 2026) list for the US 500 a standard contract value of USD 250 per index point (mini USD 50) and, on the MT4 product table, a minimum bet of 10p per point; the Germany 40 is EUR 25 per point on cash CFDs. At 10p a point a one-point US 500 move is 10p, so granularity is not a constraint for a small account; it would be for a standard contract. Figures for the other indices and the minimum-size rules on the main platform were not verified.
* **Financing.** Index CFD financing is benchmark rate plus a 3% admin fee (3.4% spread bet) per IG's pages [S]; the strategy is flat overnight in design, so financing applies only if a position is held across the 22:00 London cut-off, which the US close (21:00 London) avoids except on dates when US and UK clocks differ for a few weeks a year [I].
* **Leverage and risk.** FCA retail CFD rules apply (leverage caps, negative-balance protection, about 80% of retail CFD accounts lose money) [V earlier session].

## 5. Data options, with unverified items stated (no purchase, no download)
| Option | What it provides | Cost indicator [S, Dec 2026] | Fit | Unresolved |
|---|---|---|---|---|
| Databento (CME futures, ES) | Tick, quote and bar data from 2010 | from about USD 0.50 per GB, with a free credit offer to verify | Best fit for quotes and futures bars; Stage 1 (bars) is small in GB; Stage 3 (quotes) is larger | Total volume of the five-timestamp request; licence use terms; the cash-index series are a separate product |
| FirstRate Data (SPY bars) | 1-minute and other bars from 2000 | USD 299–399 range on the site | A direct fit for the original SPY definition including the 2000–2013 original window | Terms of use for derived data; bar-labelling convention; early-close handling; adjustment for dividends |
| Dukascopy (free CFD tick history) | Index CFD ticks from about 2011 | free | Closest to the retail instrument | Licence terms unverified; I noted a scale anomaly on one index; not an exchange record; vendor-derived quotes |
| Broker's own history | Not found | n/a | Would be the best execution record | Not available publicly |
Stage 1 total outlay is likely the low hundreds of USD [A]; Stage 3 depends on quote volume and is not estimated here.

## 6. Dependence and effective sample size
Using the scenario files, six markets with ρ = 0.1 to 0.3 give 2.4 to 4.0 effective independent markets. For a pooled test at a per-market net Sharpe of 0.3, 80% power needs 17 to 29 years; at 0.5, 6 to 10 years. Because the history is at most 15 to 25 years on most vendors, a pooled net test is informative only if the edge is at least about half of the original. Gross-effect tests (the regression of r13 on r1) are more powerful and are the Stage 1 target. Correlations of daily strategy returns across markets are assumptions until Stage 1 measures them.

## 7. Staged plan (research only), with decision criteria fixed in advance
**Stage 0 (no cost).** Management approves a written protocol: the definition in `ALPHA_R20_EMPIRICAL_REVIEW.md` section 1, the instruments, the day-exclusion rules, the periods, and the tests. Segments: 1993–2013 as literature-exposed (reproduction check), 2014–2022 as the post-publication development window, and the most recent period reserved and released only by management, consistent with R02's discipline. One registered signal (Gao r1 sign) plus the r12 and combined predictors reported but not selected.
**Stage 1 (paid, small).** Buy only the minimum bars for SPY or ES. Reproduce the original regression slope and R² on 1993–2013 within a stated tolerance; then estimate the same slope and the gross sign-timing return on 2014–2022 and the reserved period. Pass criteria, fixed now: (a) reproduction of the original sign and magnitude within a stated tolerance (a failure ends the stream as a data or definition issue first, not a finding about the effect); (b) a post-2013 slope with a one-sided 90% lower bound above zero and a point estimate at least half the original; (c) the same result under two alternative day-exclusion rules. Outcomes: PERSISTS, DECAYED (sign preserved, below half), ABSENT, or INCONCLUSIVE. No threshold changes after viewing.
**Stage 2 (conditional on PERSISTS or DECAYED with gross SR at or above 0.5).** Extend to Germany 40 and one Asia-Pacific index to measure cross-market dependence and regional replication using the same fixed definition.
**Stage 3 (conditional, separately priced).** Quote data at the entry and exit times for the US and the chosen CFD underlying, to measure realised spread and slippage; an Observer-style prospective capture of broker quotes (section 8) begins only after a separate architectural review.
**Stage-gate economics.** Proceed to a paper-trading design only if Stage 1 and Stage 3 together imply a positive net Sharpe at the measured spread with the lower confidence bound above zero; otherwise stop. Because the net edge at a halved gross edge is about 0.3 and statistically hard to confirm (review section 4), the expected outcome under decay is "interesting, unproven", so the stage-1 spend is the right size and a larger one is not justified.

## 8. Observations Observer would eventually need (documentation only; not a change request)
For each candidate market and each trading day, timestamped to the second with time zone: the broker's bid and ask for the index at about 10:00 local-equivalent, 15:00, 15:30 and at the last quoted time before the close; the cash-index close and the previous close; the bid and ask at the intended exit moment; whether the quote was derived from a futures price; session open flags (holiday, early close); the daily financing rate and admin fee at the time; margin requirement in force; minimum deal size and point value; any widening or dealing suspension in the last half-hour. Required history before any forward evaluation: a Stage 3 result first. These items imply no code in Observer until its architectural review concludes.

## 9. Risks and what would stop the stream
Post-publication decay (the central risk); regime dependence on option-market structure (the mechanism is not guaranteed to persist); measurement errors from bar-labelling and holidays; retail execution that differs from the research instrument (the quoted CFD price at 15:30 is not the ETF price); capacity is irrelevant at retail size; a small independent sample for non-US markets; and a result that is real but too small to net positive at the spread, which the arithmetic says is likely at a quarter of the original edge.

## 10. Recommendation
Approve Stage 0 (the protocol) now, and consider Stage 1 funding after reviewing the named file list and price for one vendor. The case is cheap, falsifiable and independent of R02. It makes no claim that a retail strategy exists.
