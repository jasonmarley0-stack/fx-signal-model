# Project Alpha — R02 Pre-registered Specification (DRAFT for management approval; not frozen)

2026-12-06. Register row R02. Machine-readable form: `alpha_phase0a/portfolio_lab/r02_specification_draft.json` (SHA-256 of the draft file at the time of writing `7fe004227dcd3f22349d9a46523d06799f39ca14746c76488da59dd0269cb79e`; informational only, because the frozen hash is computed after management approves the exact content). Supporting files: `ALPHA_R02_DATA_READINESS_REPORT.md`, `ALPHA_R02_POWER_TABLE.csv`, the validated lab `alpha_phase0a/portfolio_lab/` and its tests `alpha_phase0a/tests/test_portfolio_lab.py`.

**Status.** No market data has been downloaded, opened or analysed for this study. The lab was validated on synthetic fixtures only. Execution stops at the specification and data-readiness gate; management approves the exact frozen specification and evidence boundaries before any historical test.

## 1. Question and what an answer means
**Primary question (drawdown overlay).** Relative to a matched passive portfolio, does a monthly long/flat trend overlay reduce maximum drawdown by at least 25% while giving up no more than 1 percentage point of annualised net return, in data that is post-publication?

**Separate question (return enhancement).** Does the overlay raise annualised net return? Evaluated under its own pre-registered standard (§8), not as a by-product of the first.

**What ADVANCE means.** Permission to proceed to economic feasibility (cost, tax, wrapper) and independent validation. It is **not** commercial qualification. The trade-based requirements in the Alpha commercial framework (effective independent trades, profit factor and one-sided significance on net trade results) are not met by a monthly overlay study, are not claimed here, and remain in force for any product claim. Prospective tracking later verifies implementation (costs, timing, operations); it adds economic information but cannot prove the edge, because a benchmark-relative information ratio of 0.3 needs about 70 years of monthly data for 80% power.

## 2. Registered variants and trial count
Two literature-fixed rules inside **one study**; both are declared trials (**trial count = 2**, entered in the programme ledger). No third variant, no parameter search.

| ID | Rule (signal at month-end t, applied to month t+1) | Source |
|---|---|---|
| V1_MA10 | Invested in an asset if its total-return index is above the simple mean of its last 10 month-end levels, including the current one; otherwise that asset's weight is held in cash | Faber (2007; updates 2009, 2013) |
| V2_SIGN12 | Invested if the compounded 12-month asset total return exceeds the compounded 12-month cash return | Moskowitz, Ooi, Pedersen (2012) |

Neighbouring parameters (for example 9 or 11 months) appear only in the robustness set and cannot change a classification. Code: `portfolio_lab/rules.py`; a future-perturbation test confirms signals at month t are unchanged when later returns are altered.

## 3. Comparators and the four-way attribution
1. **Matched passive**: same assets and strategic weights as the overlay, monthly rebalanced to target, identical cost model. This is the primary comparator.
2. **Diversified passive reference**: 60/40 (primary) and 80/20 (secondary) equity/bond.
3. **Cash**: the risk-free total-return series.

Exact additive decomposition of annualised arithmetic mean return (`portfolio_lab/attribution.py`, tested to 1e-12):

* *Asset allocation* = matched passive − reference.
* *Market exposure* = exposure-matched static blend (matched passive scaled by the overlay's average invested fraction, remainder in cash) − matched passive.
* *Active timing* = overlay − exposure-matched static blend (net of the overlay's extra costs).

Volatility and maximum drawdown are reported for all four portfolios. A drawdown reduction that the static blend reproduces is exposure reduction, not timing skill, and is labelled so.

## 4. Universe and tiers (primary universe must be approved before data access)
| Tier | Assets | Why |
|---|---|---|
| **Primary P_US** | US equity total return 60%, US 10-year government bond total return 40%, cash | Only tier for which long free monthly total-return sources are identified (data-readiness report). Matched passive equals the 60/40 reference, so the allocation effect is zero by construction. |
| Secondary S_GLOBAL | Faber's five asset classes at 20% each: US equity, developed ex-US equity, government bonds, real estate, commodities | Included only for assets whose series pass licence, total-return and point-in-time checks. Reported as secondary; cannot rescue a failed primary. No free long-history licensed source for real estate or commodity total returns was verified. |
| Tertiary T_UCITS | GBP-investable UCITS ETFs (history from about 2008–2012) | Implementation-realism check only. |

**Total return rule.** Total-return series only. A price-return series is rejected in code (`PriceReturnSubstitutionError`). If a bond total return must be constructed from yields, the construction (par-bond price change plus coupon accrual) is declared, validated against an independent series and labelled CONSTRUCTED_TOTAL_RETURN. Currency: primary analysis in the series' home currency (USD); a GBP-investor conversion uses an FX series via `to_base_currency` and is secondary. Cash returns use a declared risk-free series.

## 5. Evidence segments and previous exposure
| Segment | Period (proposed) | Role | Use |
|---|---|---|---|
| E | inception – 2006-12 | Literature-exposed | Reproduction check that the implementation matches published qualitative facts; descriptive only; **excluded from any advancement decision** |
| P | 2007-01 – 2022-12 (about 16 years) | Post-publication | **Primary advancement analysis**, each variant evaluated once under the frozen specification |
| Z | 2023-01 – latest complete month at freeze | Reserved final | One confirmatory read only if P returns ADVANCE or INCONCLUSIVE; a second read is blocked by `SegmentGuard` |

**Post-publication does not mean untouched.** Declared exposure: (i) Faber's 2009 and 2013 updates used 2008–2012 data, so part of P was examined by the rule's author; (ii) the 2008–09, 2020 and 2022 drawdowns are known to the researcher from general knowledge (no R02-asset data has been opened in Project Alpha; earlier Alpha work used only FX data from 2021–2026); (iii) trend studies published after 2007 (e.g. Hurst–Ooi–Pedersen, Georgopoulou–Wang, which extends to 2015) have examined overlapping periods. Segment P is therefore **post-publication but researcher-exposed**; only Z is intended to be unexposed, and it is short.

All reads pass through `SegmentGuard`: it requires the approved specification hash, blocks every month outside authorised segments, and makes reserved reads once-only (negative tests in the suite).

## 6. Execution, costs and timing
* Signal at month-end close, traded at that close (lag 0, literature convention); the pre-registered robustness case is a **one-month delay**. A next-day-execution analysis needs daily data and is not part of this specification.
* Costs (scenario values [A], to be replaced by verified fund and platform schedules before approval): half-spread 5 bp one way per risky asset; fund charge 10 bp a year on invested weights; cash leg free. **Stress: transaction costs doubled; fund charges not doubled.** Costs are applied identically to the overlay and to every passive comparator, so differences are timing, not accounting.
* Pre-ETF history carries the same cost assumptions and is labelled non-realistic. Tax and wrapper effects are not modelled here (see the capital and implementation matrix).
* Warm-up months are excluded, never imputed; the simulator raises on any NaN signal inside the window.

## 7. Inference, multiplicity and power (set before any data)
* **Primary statistic.** Annualised arithmetic excess return of overlay over matched passive (12 × mean monthly difference).
* **Interval.** Paired circular moving-block bootstrap on monthly differences; block 12 months primary, 6 and 24 months in robustness; 5,000 resamples, seed 20261206; 90% one-sided lower bound = 10th percentile. The p-value against the −1pp margin uses the repository's null-centred paired block test (`lab.stats.paired_block_test`) on the shifted differences.
* **Multiplicity.** Holm across the two variants; an adjusted p ≤ 0.10 is the family-level equivalent of the 90% bound.
* **Drawdown and Sharpe.** Reported with paired-bootstrap percentile intervals; the classification uses their point estimates (a drawdown statistic has no reliable small-sample interval, and a block of 24 months cannot reproduce multi-year episodes: stated limitation).
* **Three different power questions, never mixed** (`ALPHA_R02_POWER_TABLE.csv`; all values are scenarios [A]):
  1. *Probability that the 90% lower bound on annualised excess exceeds −1pp* (closed form). With tracking error 4.5% and no design effect: at **true zero excess**, 28% at 10 years, 39% at 20, 47% at 30, 61% at 50, 80% at 90 years; at true +1pp, 55%, 76%, 88%, 97%; at true +2pp, 80%, 96%. With a design effect of 1.5 the zero-excess figures fall to 24%, 32%, 39%, 50% and 67%. At tracking error 6% and zero excess they are 23%, 30%, 36%, 46% and 62%.
  2. *Power of an information-ratio test* (excess/tracking error): at IR 0.1, 17% (10 years) to 37% (90 years); at IR 0.3, 37%, 52%, 64%, 80%, 94%.
  3. *Power to detect a Sharpe-ratio difference of two highly correlated portfolios* (base Sharpe 0.4, correlation 0.9): at ΔSR 0.1, 26% (10 years), 35%, 43%, 56%, 74% (90 years); at ΔSR 0.2, 48%, 68%, 80%, 93%, 99%.
* **Monte Carlo on synthetic worlds** (not market data): in an iid world with no predictability the overlay's mean excess is about −2pp a year (it forgoes the equity premium while in cash) and the all-criteria advance rate is 1–3%, so the false-advance rate is low. In a persistent-bear-regime world where the rule is designed to help (mean excess +1.5 to +1.8pp), maximum drawdown is cut by at least 25% in 71–91% of runs, yet the probability of passing **all** criteria including the lower bound is only 22% at 10 years, 32% at 20 and 37–41% at 30 (V1: 52% and V2: 49% at 50 years).

**Consequence for the −1pp lower-bound criterion (design problem for management).** With a 16-year primary segment, the criterion will often be INCONCLUSIVE even when the rule genuinely helps, because the standard error of annualised excess (about 1.1–1.4%) exceeds the 1pp margin. This does not weaken the DO_NOT_ADVANCE side, which still triggers on any failed point-estimate criterion or an upper bound below −1pp. Options, in order of my preference [I]: (a) keep the criteria and accept INCONCLUSIVE as the likely honest outcome, treating it as a reason to continue only through long-history replication on additional markets and prospective shadow tracking, never a re-test of P; (b) widen the margin to −2pp; (c) lower the confidence to 80%. These are pre-data choices and cost nothing to change now; they cannot be changed after P is read.

## 8. Criteria and classification
**Drawdown-overlay advancement (all required).**
1. Maximum drawdown reduction versus matched passive ≥ 25% (point estimate).
2. Annualised net excess return ≥ −1pp (point estimate).
3. 90% lower bound on annualised excess > −1pp (Holm-adjusted across the two variants).
4. Net Sharpe ratio (excess over cash) improved versus matched passive (point estimate).
5. Doubled-cost and one-month-delay runs each keep annualised excess ≥ −1pp.
6. Not dependent on one crisis or asset class: leave-one-episode-out (2008–09, 2020, 2022) and, when three or more risky assets, leave-one-asset-class-out; criteria 2 and 4 must hold in every exclusion and the drawdown reduction must stay ≥ 15% in each (**the 15% is my proposal [A]; management to set**). Concatenating the remaining months creates an artificial path, a stated limitation.

**Classification** (`portfolio_lab/study.classify`, boundary-tested):
* **ADVANCE**: all of the above.
* **DO_NOT_ADVANCE**: any point-estimate criterion (1, 2, 4) fails, or the 90% upper bound of annualised excess is below −1pp.
* **INCONCLUSIVE**: all point estimates pass but criterion 3, 5 or 6 is not cleared.

**Return-enhancement standard (separate).** ADVANCE-RE requires annualised net excess ≥ +1pp, 90% lower bound > 0, improved net Sharpe, and the stress checks in 5. Expected to be rarely met on this sample length (power table).

**Meaning of outcomes.** ADVANCE → economic feasibility, one read of Z, independent re-implementation. INCONCLUSIVE → no re-test of P; options are extension to further markets (needs approval and licensed data) and prospective shadow tracking. DO_NOT_ADVANCE → the investigation concludes and is preserved; the programme continues (a single stream's failure is not a programme-level rejection).

## 9. What was built and tested without data
`alpha_phase0a/portfolio_lab/`: `segments.py` (plan, guard, once-only reserved reads), `series.py` (licence ledger, total-return enforcement, validation, currency conversion), `rules.py`, `metrics.py` (Sharpe and information ratio kept distinct), `simulator.py`, `attribution.py`, `inference.py`, `power.py`, `fixtures.py`, `study.py`. Tests: 34 new, all synthetic; full repository suite 341 passed. No code path loads files from disk.

## 10. Stop conditions and approvals needed
Stop and report if any series lacks a licence-ledger entry or is a price-return series without a declared total-return reconstruction, any month outside authorised segments is read, or the specification hash differs from the approved one. **Management must approve before execution:** the exact content of this specification; segment boundaries; the primary universe tier; the data sources and licence acceptance; the advancement and return-enhancement thresholds (including options (a)–(c) above and the 15% concentration floor); and the cost scenario values once verified.

## 11. Limits
Cost values, tracking-error and Sharpe scenarios and the 15% floor are assumptions. Power numbers are normal approximations or synthetic-world Monte Carlo, not properties of real markets. The block bootstrap cannot represent dependence longer than its block. Faber's rule parameters come from a practitioner paper with a single-author backtest and some risk of snooping in the chosen window [S].
