# R20 Stage 0 Research Protocol: Market Intraday Momentum in SPY (FINAL DRAFT FOR APPROVAL)

Date: 2026-12-06. Behavioural validation only. This protocol registers what will be computed, on which periods, with which tolerances and decision rules, before any data are bought or read. It does not specify, optimise or test an operational trading strategy; executable retail cost validation is a separate later stage (section 12). No data purchase, download, account, credential or order is authorised by this document.

## 1. Instrument and why
Primary instrument: **SPY** (SPDR S&P 500 ETF), as in Gao, Han, Li and Zhou (JFE 2018). E-mini futures are not an equivalent replication (different trading hours, a nearly 24-hour "previous close", a different closing mechanism) and remain a separate research opportunity (Baltussen et al. use a related predictor).

## 2. Exact definitions (preserved from the original)
For trading day t, with 13 half-hour intervals from 09:30 to 16:00 US Eastern time:
* p0 = official 16:00 close of day t−1; p1 = price at 10:00; p12 = price at 15:30; p13 = price at 16:00 (official close of day t); p(11) = price at 15:00.
* **r1 = p1/p0 − 1 (overnight-inclusive: previous close to 10:00)**; r12 = p12/p(11) − 1 (15:00 to 15:30); r13 = p13/p12 − 1 (15:30 to the close).
* Primary regression: r13 = α + β r1 + ε. Registered secondary: r13 on r12; r13 on r1 and r12.
* Timing strategy η(r1): long the market over the last half-hour if r1 > 0, short if r1 < 0, flat otherwise and flat after the close. Also η(r12) and η(r1, r12) (trade only when both signs agree), as in the original.
* Alternative definitions (reported, never substituted): r1 measured from the open (excludes the overnight gap); r1 with unadjusted (not dividend-adjusted) prices; Baltussen's previous-close-to-15:30 predictor. These are different signals and are not called replications.
No parameter (grid, threshold, sign rule) may be changed after data are read.

## 3. Evidence segments and publication exposure
| Segment | Dates | Role | Exposure |
|---|---|---|---|
| S0 | 1993-02-01 to 1999-12-31 | not available from the proposed vendor (SPY bars start 2000-01-03) | literature evidence only (Gao sample start 1 Feb 1993) |
| S1 | 2000-01-03 to 2013-12-31 (about 3,520 days) | overlapping reproduction | inside the original sample; fully literature-exposed |
| S2 | 2014-01-02 to 2017-12-29 (about 1,010 days) | historical extension | partly exposed: Gao first draft March 2014 (Dec 2015 version; blog coverage Aug 2014), journal publication August 2018; Li, Sakkas and Urquhart (online 21 Jan 2021) cover 2005–2017 for 16 developed markets including the US |
| S3 | 2018-01-02 to 2022-12-30 (about 1,257 days) | **primary later-persistence investigation** | after first circulation and, from August 2018, after journal publication; Baltussen et al. (online 4 May 2021; futures, predictor differs) cover to 2020; Zarattini, Aziz and Barbon (first version 10 May 2024; version 3 Feb 2025) examine a different SPY rule over 2007–early 2024 |
| S4 | 2023-01-03 to 2026-11-30 (about 990 days) | reserved; no automatic release | partly visible through Zarattini et al. (to early 2024) and public market history |
Statement of exposure: none of S1–S4 is pristine out-of-sample; the researcher knows the general market path. What is fixed here, before any read, are definitions, tolerances, windows and decision rules. S4 is sealed at ingestion and released only by written management decision after S3 is classified.

## 4. Data and anchor-price rules
* Primary analysis uses **30-minute bars** (09:30–16:00 grid) from the proposed vendor (stamped at bar start, US Eastern time per its FAQ). The one-minute bars are used for quality control (bar labelling, close semantics, DST) and for Gao's first-half-hour volatility conditioning, never to alter the primary definitions.
* Price at 10:00 = close of the bar stamped 09:30; price at 15:00 = close of the bar stamped 14:30; price at 15:30 = close of the bar stamped 15:00; price at the close = official close (below).
* **Official-close semantics.** Primary p13 and p0 = the vendor's daily close, provided the pre-registered check passes: on at least 99.5% of complete days the daily close lies within 0.10% of the close of the 15:30 bar (and the 1-minute 15:59 bar). If the check fails, p13 = close of the 15:30 bar and the closing-auction print is documented as excluded. The alternative is run as a registered sensitivity. Whether the vendor's bars include the closing auction print is not stated on its pages; it is resolved at the sample or delivery inspection (section 13), before any statistic is computed.
* **Corporate actions.** The overnight return is dividend-adjusted: on an ex-dividend day, p1 is increased by the dividend (derived from the ratio of unadjusted to split+dividend-adjusted daily closes) before computing r1, so the overnight return is a total return. Unadjusted r1 is a registered sensitivity. SPY has had no split in the sample; any split found is a stop condition.
* **Complete-day rule.** A day is used only if the exchange calendar shows a full regular session ending 16:00 and all of p0, p1, p(11), p12 and p13 exist. Excluded: holidays, special closures (for example 2001-09-11 to 09-14, 2004-06-11, 2007-01-02, 2012-10-29/30, 2018-12-05), early-close days (13:00 ET), days with any missing anchor, and days with daily volume below 500,000 shares (a proxy for Gao's fewer-than-500-trades filter, which cannot be applied without trade counts) [A]. Calendar source: the NYSE's published holiday and early-close calendar, not the vendor file. A vendor day absent from the calendar, or a calendar day absent from the vendor file, is counted and excluded. No imputation or stale-price filling. If more than 2% of days are excluded for missingness in any calendar year, stop and investigate.
* **DST and time zone.** The vendor stamps US Eastern time. Check that the first regular-session bar is 09:30 on at least 99.5% of days, with named checks on every DST transition week (US rules changed in 2007: before 2007, first Sunday in April to last Sunday in October; from 2007, second Sunday in March to first Sunday in November). Any week where the first bar is mis-stamped is excluded and counted; a systematic one-hour shift in a period is a stop condition.

## 5. Replication tolerances (S1, 2000-01-03 to 2013-12-31)
The published whole-sample figures (1993–2013, Newey–West t-statistics): R² of r1 regression 1.6% (0.8% excluding 12/2007–6/2009, 4.1% inside it); η(r1) average return 6.67% a year, standard deviation 6.19%, Sharpe 1.08, NW t 4.36; always-long last half-hour −1.11% (not significant); buy-and-hold daily 6.04%, Sharpe 0.29. Reproduction **passes only if all hold**:
* R1: β̂ > 0 and HAC t ≥ 1.96.
* R2: R² between 0.8% and 3.2% (published ex-crisis value to twice the published whole-sample value) [A].
* R3: η(r1) mean gross annual return between 3.4% and 10.0% (the published 6.67% ± two standard errors of a 14-year window, about 1.65 points each) and HAC t ≥ 1.96.
* R4: the sign of every registered benchmark's published comparison agrees (η(r1) Sharpe above always-long and above daily buy-and-hold).
* R5: data-quality gates in section 4 pass, with at least 3,400 usable days.
Expected t if the published effect is real: about 3.3 in this window, so the chance of passing R1 is about 91% if the effect is as published [A, from the published t scaled by the square root of sample size]. Ranges were fixed from published numbers and sampling arithmetic, not from data.
**If reproduction fails** the persistence analysis is not run. A pre-listed diagnostic set may then be examined, each recorded: bar-label offset by one bar, official-close alternative, unadjusted prices, time-zone offset, early-close handling. No other change, no parameter search, and a pass after diagnostics is reported as "reproduced after definition correction D_k", never as an original pass. If it still fails the stream pauses and management decides.

## 6. Primary persistence test (S3, 2018-01-02 to 2022-12-30)
Primary statistic β̂ (r13 on r1, dividend-adjusted overnight). Inference is dependence-aware: Newey–West HAC standard error with lag floor(4(n/100)^(2/9)) (7 days for n ≈ 1,257), and a circular block bootstrap of (r1, r13) day pairs (block 20 days, 5,000 resamples, seed 20261206) as a registered robustness check. Both give a 90% two-sided interval; the HAC interval is the decision interval. Heavy tails (the original reports kurtosis near 16) and 2020 are examined by reporting the result with and without the five days of largest |r1| and the COVID window (reported, not decisive). The comparison baseline is β̂₀, the S1 estimate from the same pipeline; H = 0.5 β̂₀. Uncertainty in β̂₀ is not propagated (stated limitation), with a sensitivity using the published whole-sample R² as an alternative baseline.

## 7. Economic return and benchmarks
Daily gross return of η(r1) = sign(r1) × r13; annualised mean = 252 × mean; Sharpe = mean/SD × √252 (no financing: the position is flat overnight). Benchmarks as in the original: always-long last half-hour, buy-and-hold close-to-close (total return), random timing (coin flip, 10,000 draws, seed 20261206, reported as a distribution), η(r12), η(r1, r12). Comparisons use paired differences with the same HAC and bootstrap. **Costs in Stage 1 are illustrative only**: a hypothetical proportional spread (0.5bp and 1.2bp round-trip, the second the ETF spread Gao reports after 2005) charged once a day, plainly labelled hypothetical. They do not validate executable retail costs.

## 8. Classification: decay versus imprecision
With L and U the 90% interval limits of β̂ in S3:
* **PERSISTS**: L > 0 and β̂ ≥ H.
* **DEMONSTRATED_DECAY**: U < H (the data exclude a halving); sub-labelled "present but decayed" if L > 0, "absent or negligible" if L ≤ 0.
* **IMPRECISE**: otherwise. In particular a point estimate below H with U ≥ H is **not** evidence of decay; it is an imprecise estimate. Likewise L ≤ 0 with U ≥ H cannot separate absence from persistence.
All three are reported with the full interval, the interval as a fraction of β̂₀, and the power table below. The same rule is applied to the pooled 2014–2022 slope (secondary) and later to the pooled S3 + S4.

## 9. Power for the actual primary window (`ALPHA_R20_STAGE0_POWER.csv`)
Scaling the published HAC t-statistic by the square root of sample size (normal approximation, scenarios [A]): in S3 (about 1,257 days) the expected t is **1.99** if the true effect equals the published whole-sample effect (1.71 if it equals the ex-crisis effect). Probabilities of each outcome, whole-sample baseline:
| True effect as a fraction of the baseline | P(PERSISTS) | P(DEMONSTRATED_DECAY) | P(IMPRECISE) |
|---|---|---|---|
| 1.00 | 0.64 | 0.00 | 0.36 |
| 0.50 | 0.26 | 0.05 | 0.69 |
| 0.25 | 0.13 | 0.13 | 0.75 |
| 0.00 | 0.05 | 0.26 | 0.69 |
The 90% interval half-width is about 0.83 of the baseline effect. Consequence, stated plainly: **S3 alone can neither reliably confirm persistence (64% when the effect is as published) nor demonstrate decay (26% even when the effect is zero); IMPRECISE is the most likely outcome in every scenario except full persistence.** Pooling S2 and S3 (about 2,260 days) raises P(PERSISTS | full effect) to 0.85 and P(DECAY | zero effect) to 0.38; adding S4 later gives a similar gain. The protocol therefore registers the pooled 2014–2022 estimate as a secondary result and treats S3 as primary as directed; this limitation is the principal finding about what Stage 1 can deliver. S1 power is high (expected t about 3.3).

## 10. Multiplicity
One primary hypothesis (β > 0 in S3 at one-sided 5%, equivalent to L > 0 in the 90% interval). Registered secondaries: pooled 2014–2022 slope, η(r1) gross return, r12 and the joint predictor, with Holm over the three non-slope secondaries at α = 0.10, reported but unable to alter the primary classification. Sensitivities and alternative definitions are not tests. The trial count for the programme ledger is 1 primary + 3 secondary.

## 11. Commercial qualification
The existing trade-based commercial qualification requirements (including the effective-trade criterion in the programme documents) are retained for any eventual strategy. A PERSISTS result is behavioural evidence only and does not satisfy them, does not show net profitability, and does not authorise trading.

## 12. Behavioural versus executable validation
Stage 1 (this protocol) concerns the statistical behaviour of SPY half-hour returns. Whether a UK retail index CFD can capture it is a separate Stage 3: broker quotes at entry and exit, spread distribution in the final half-hour, slippage, financing, margin, execution at the close. Neither stage's result substitutes for the other.

## 13. Pre-purchase checks and approvals
1. Approve this protocol (definitions, tolerances, windows, classification, reserved segment).
2. At the purchase gate: approve the vendor dataset (`ALPHA_R20_STAGE1_PROCUREMENT_BUSINESS_CASE.md`), or approve downloading the vendor's free SPY sample first to resolve closing-print semantics and column layout (sample not downloaded).
3. Ingestion splits S4 into a sealed file before any statistic is computed; the ledger records hashes.
Open design decision for management: whether to accept S3-alone as the primary despite its power (section 9) or add the pooled 2014–2022 slope as co-primary. Default: S3 primary, pooled secondary.
