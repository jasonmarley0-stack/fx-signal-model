# Project Alpha Phase 4: Pre-registered Strategy Specifications (Gate E submission)

**Specification only.** No Phase 4 hypothesis has been backtested, inspected on historical data, optimised or run on prospective data. Every value below is a conventional unit stated with its rationale. This document is generated from the hashed JSON files in `alpha_phase0a/phase4_specs/` by `alpha_phase0a/spec_registry.py --render`; the JSON files are the normative source and their SHA-256 values are in `ALPHA_SPECIFICATION_MANIFEST.md`. The specifications bind only after Gate E approval; any later change requires a new version and a new hash.

## Index

| ID | Family | Name | Primary horizon / window | File SHA-256 (first 16) |
|---|---|---|---|---|
| TC-1 | trend_continuation | Volatility-scaled 20-day time-series momentum | 10 trading days | `d6519bc9d156748d` |
| TC-2 | trend_continuation | Pullback continuation inside an established 60-day trend | 5 trading days | `f7732e43d4bfb917` |
| MR-1 | mean_reversion | Three-day overshoot reversal in non-trending conditions | 5 trading days | `e633ab2ad880f6aa` |
| VB-1 | volatility_compression_breakout | Compression-to-breakout (20-day channel after range contraction) | 10 trading days | `cb8a51f8050d36f4` |
| VB-2 | volatility_compression_breakout | Range-expansion thrust closing at the day's extreme | 5 trading days | `13388e11d7b74114` |
| RS-1 | relative_currency_strength | Weekly cross-sectional currency momentum on USD legs | 5 trading days | `9294fd63b0225898` |
| SS-1 | session_behaviour | European-hours depreciation of EUR, GBP and CHF against USD | 5 hours | `73d3a479ef5cc3f1` |
| SS-2 | session_behaviour | European-morning direction continues into New York hours | 6 hours | `f2782a0643f37868` |

Shared conventions: `csc_v1.0.0.json` (SHA-256 `0034021cdb838b96aead45a06d6fdb15e8e4249f4ff752afa054c90bae691b4b`). Every hypothesis below inherits the CSC exactly as written there; section 0 summarises the CSC for the reader's convenience; the JSON file is normative.

## 0. Common Specification Conventions (CSC) summary

### CSC: clocks

- **daily_bar**: O_d = open of the first H1 bar of the day, H_d / L_d = max high / min low of its H1 bars, C_d = close of its last H1 bar (the bar ending at 17:00 New York).
- **decision_instant_daily**: t_d = 17:00 America/New_York at the end of trading day d. Daily-family decisions are taken only when t_d falls on Monday, Tuesday, Wednesday or Thursday (the exit/entry clock then never lands on a Friday-close closure when horizons are multiples of 5 trading days).
- **local_time_zones**: london = Europe/London; new_york = America/New_York
- **trading_day**: NY trading day: 17:00 America/New_York to the next 17:00 America/New_York. Valid trading days are Monday to Friday NY-days containing at least 12 H1 bars. Invalid days are dropped from the day index. All daily indices d, d-1, ... refer to valid trading days.

### CSC: indicators

- **atr**: ATR_n,d = (1/n) * sum_{i=0}^{n-1} TR_{d-i}  (simple mean; n = 14 unless stated)
- **return**: r_d = ln(C_d / C_{d-1})
- **sigma60**: sigma60_d = sample standard deviation (ddof = 1) of r_{d-59}, ..., r_d
- **true_range**: TR_d = max(H_d - L_d, |H_d - C_{d-1}|, |L_d - C_{d-1}|)
- **warm_up**: A signal requires every lookback it uses to be fully populated; otherwise the day is a warm-up day with no signal (not an error, not imputed).

### CSC: state_and_fresh_signals

- **fresh**: A signal fires at a decision day d only if S_d != 0 and S_d != S_{d-1} (a transition into a long or short state). A persisting state fires nothing.
- **state**: Each daily rule defines a state S_d in {-1, 0, +1}, computed on every valid trading day (including Fridays).

### CSC: entry

- **calendar_rule_strategies**: A strategy whose schedule is fixed in advance and uses no signal information (SS-1) enters at the scheduled bar open with no added buffer.
- **execution_price**: Long entries execute at ask = mid_open + s/2; short entries at bid = mid_open - s/2, with s the modelled spread (cost model below).
- **latency_buffer_minutes**: 60
- **rollover_avoidance**: The 17:00 New York rollover bar is never an entry bar for the daily families.
- **rule**: Entry target instant = decision instant + 60 minutes (covers scanner latency; the observed scanner logged real signals 27.5 s to 20.8 min after the bar close). The entry bar is the H1 bar opening at exactly that instant (tolerance 60 s). If no such real bar exists the signal is missed_entry: excluded from performance and reported as a miss rate; no price is created.

### CSC: exit

- **closure_delayed_exit**: If the target instant falls in a closure (no real bar within 120 s), exit at the first real traded H1 open after the target within 96 hours; if none exists the trade is indeterminate and excluded and reported. No price is carried forward, interpolated or manufactured.
- **freshness**: An exit price older than 120 seconds relative to the target instant is not accepted.
- **no_target**: No profit target exists in any Phase 4 specification, so there is no stop/target ordering ambiguity.
- **stop**: Catastrophic protective stop at D = 2.0 x ATR14 (price distance from entry mid). Evaluated on every H1 bar after entry: the stop triggers when the executable-side price (bid for longs, ask for shorts, modelled as mid -/+ s/2 of that bar) reaches the stop level. Fill at the stop level, or at the bar's executable-side open if that open is already beyond the stop (gap). There is no profit target. Stage 1 is stop-free by definition.
- **time_exit**: Scheduled exit target = same clock time (18:00 New York for daily families) on the N-th valid trading day after the entry day, N in {5, 10}. For hour-based windows the target is entry + the stated hours. Exit executes at the open of the H1 bar at the target instant, long exits at bid = mid - s/2, short exits at ask = mid + s/2.

### CSC: position_rules

- **one_trade_per_signal**: Each fired signal is one trade sized at 1R risk; no pyramiding, scaling or reversal.
- **pair_lock**: A pair accepts a new signal only if no earlier position in that pair has a nominal exit instant after the new signal's entry instant. The lock runs to the NOMINAL exit time even if a stop ends the trade earlier, so Stage 1 (stop-free) and Stage 2 (stops) have identical signal populations.

### CSC: risk_normalisation

- **R_unit**: D = 2.0 x ATR14 at the decision instant (price units). 1R = D. Signed return in R = direction * (exit_price - entry_price) / D.
- **gross_R**: Computed from mid-to-mid prices (Stage 1).
- **net_R**: Computed from executable prices, modelled spread, slippage scenario and financing (Stage 2 onward).

### CSC: costs

- **financing**: Daily financing at each 17:00 New York roll the position is open, with the Wednesday roll counted as three days (standard spot value-date convention, to be verified against provider documentation). Proxy rate = (policy-rate differential of the two currencies, FRED short-rate series as in carry_system/fred_rates.py) plus a provider markup sensitivity of 0, 1 and 2 percent per annum. Reported separately from spread cost.
- **five_day_sample_limitation**: The existing observed spread distribution is a 5-day sample (2026-11-29..12-04). It is a scenario input, never evidence of five-year execution costs.
- **primary_stage2**: Per pair and session bucket (Asia, London, London-NY overlap, NY afternoon, rollover) median of acquired bid/ask H1 open spreads, if the WP23 acquisition is approved. If it is not approved the primary is the static snapshot in src/spreads.py (conservative) and Stage 2 results are labelled PROVISIONAL.
- **slippage_scenarios_fraction_of_spread**: 0.0; 0.5; 1.0
- **stress**: p95 of the same session-bucket distribution; static snapshot in src/spreads.py; 1.5 x primary

### CSC: inference

- **ci_level**: 0.95
- **effective_sample_size**: ESS = s^2 / Var_bootstrap(mean), the variance-ratio estimator of alpha_phase0a/block_bootstrap.py. It is distinct from the count of trading-day clusters.
- **equivalence**: No equivalence claim is made from non-significance.
- **family_wise_correction**: Holm; Benjamini-Hochberg q reported descriptively.
- **method**: Moving-block bootstrap over calendar days (circular, empty days retained, ratio estimator for pooled means).
- **p_value**: Two-sided bootstrap p-value against zero.
- **primary_block_days**: 5
- **resamples**: 10000
- **seed**: 20261206
- **sensitivity_block_days**: 1; 2; 3; 5; 10; 20

### CSC: benchmarks

- **E_cross_section**: Same-decision-date benchmark for relative-strength legs: same direction, pair drawn uniformly from the other six USD pairs on that date, K = 100 draws.
- **E_permutation**: Direction-permutation benchmark: within pair x calendar half-year strata, signal directions are randomly permuted across the signal days, K = 200 permutations; the benchmark value is the mean over permutations.
- **E_placebo_window**: Deterministic placebo-window benchmark for fixed calendar windows: the mean signed R, same pair, same direction, same duration, same trading day, over every admissible alternative window. Admissible windows do not overlap the test window, do not intersect the 16:00-18:00 New York rollover buffer and lie inside the same NY trading day.
- **E_timing**: Matched random-timing benchmark. For each signal, draw K = 100 random decision days of the same pair, same direction, same calendar half-year, satisfying the same eligibility, entry, exit and pair-lock-free rules (draws are not pair-locked); benchmark value e_i is the mean signed R of the draws.
- **naive_secondary**: Each specification names one secondary naive rule reported descriptively; it is never part of the primary family.

### CSC: stage gates (normative text is in `ALPHA_ALTERNATIVE_RESEARCH_PROTOCOL.md`)

- **stage1** (Market-behaviour effectiveness): labels: ['PASS', 'REJECT_NO_EFFECT', 'REJECT_REVERSE_EFFECT', 'REJECT_BELOW_COST', 'INCONCLUSIVE_UNDERPOWERED']; pass_all_of: ['Delta > 0', 'Holm-adjusted p < 0.05', 'mean gross R >= mean modelled round-trip cost in R at the 5-day-sample p50 spread (break-even screen)', 'n_signals >= 150', 'ESS >= 100']; primary_comparisons_max: 8; reverse_effect_note: A significant reverse effect is recorded but never converted into a reversed strategy; that would be a new hypothesis needing its own pre-registration.; statistic: Delta = mean_i (gross_R_i - e_i) at the hypothesis' primary horizon, vs its named primary benchmark; test: two-sided paired MBB p-value, Holm over the Stage 1 family at alpha = 0.05
- **stage2** (Cost-adjusted economic feasibility): bonferroni_over_survivors: True; pass_all_of: ['net PF at the primary cost >= 1.30', 'net mean R > 0 under the p95 spread stress', 'bootstrap probability that net mean R > 0 is at least 0.80 (screen; confirmation is prospective)']; population: Stage 1 survivors only
- **stage3** (Historical robustness and chronological assessment): folds: five consecutive folds starting 2021-12-05: four 12-month folds ending 2022-12-04, 2023-12-04, 2024-12-04 and 2025-12-04, and a fifth fold of 2025-12-05 to 2026-06-04 (half length); a fold with fewer than 20 trades is uninformative; pass_all_of: ['at least 3 informative folds and net mean R > 0 in at least 4 of 5 folds (or all informative folds if fewer than 5)', 'leave-one-pair-out net PF >= 1.15 for every omitted pair', 'every predefined one-at-a-time sensitivity point has net mean R > 0 and at least two thirds have net PF >= 1.30', 'no single pair contributes more than 40 percent of total net R; no single calendar quarter more than 25 percent', 'lower bound of the 95 percent MBB interval of net mean R > 0 at the primary block length']; walk_forward_note: No parameter is fitted, so no re-estimation is possible or implied; chronological folds test stability of a fixed rule. Rolling trailing windows inside a rule are point-in-time by construction.
- **stage4** (Frozen prospective qualification): futility_look: one non-binding-for-success look at ESS = 250: stop for futility if the 80 percent one-sided upper confidence bound of net mean R is <= 0; no early success claim is permitted; max_concurrent_candidates: 2; success: ['ESS >= 500 on prospective trades only', 'net PF >= 1.30 at observed prospective execution costs', 'robust positive expectancy as defined in retained_qualification_thresholds', 'management-approved risk, drawdown and concentration limits satisfied']

### CSC: retained qualification thresholds

- **cost_adjusted_profit_factor_min**: 1.3
- **min_effective_out_of_sample_trades**: 500
- **net_expectancy**: robust positive: net mean R > 0 with the lower bound of the two-sided MBB confidence interval (level 1 - 0.05/k, k = number of candidates frozen concurrently) above zero, and net mean R > 0 under the p95 spread stress
- **note**: Thresholds are retained from ALPHA_FROZEN_RESEARCH_PROTOCOL.md and are never optimisation targets or relaxed for unsuccessful candidates.

## TC-1: Volatility-scaled 20-day time-series momentum

*Family:* trend_continuation  |  *Version:* 1.0.0  |  *Convention:* CSC 1.0.0

**Hypothesised behaviour.** When a pair's trailing 20-trading-day return is large relative to its own recent volatility, the following 10 trading days earn a return in the same direction on average, before costs.

**Economic rationale.** Gradual information diffusion, slow-moving policy-rate repricing and trend-following flows can produce serial correlation in daily FX returns at weekly-to-monthly horizons. Time-series momentum in currencies is described in the academic literature, although it is reported to have weakened in some more recent samples; the prior is therefore moderate, not high.

**Statistical rationale.** Volatility scaling makes the trigger comparable across pairs and regimes. Requiring a fresh crossing counts a persistent trend once rather than many times. The estimand is a single fixed-horizon mean signed return, with no parameter fitted at test time.

**Expected to work when.** Persistent policy-divergence regimes, directional multi-week trends, low reversal volatility.

**Expected to fail when.** Range-bound or choppy regimes, abrupt policy pivots, risk-off reversals, trend exhaustion; financing charged against the position direction can exceed the drift.

**Required data.** H1 mid candles of the pair, aggregated to NY trading-day bars per CSC. Warm-up 61 trading days (60-day volatility, 20-day lookback).

**Point-in-time availability.** All inputs are daily bars closed at the 17:00 New York decision instant; the entry occurs 60 minutes later.

**Parameters (fixed before any data is examined).** `horizon_days` = 10, `lookback_days` = 20, `sigma_window_days` = 60, `z_threshold` = 1.0

**Signal construction.**

- z_d = ln(C_d / C_{d-20}) / (sigma60_d * sqrt(20))
- S_d = +1 if z_d >= +1.0; S_d = -1 if z_d <= -1.0; otherwise S_d = 0
- A signal fires at decision day d (Mon-Thu) if S_d != 0 and S_d != S_{d-1}; direction = S_d

**Timeframe and cadence.** Daily bars; one decision per pair per trading day at 17:00 America/New_York, Monday to Thursday.

**Entry eligibility.** CSC entry rule: H1 bar opening at decision + 60 minutes within 60 s, else missed_entry; fresh-signal rule; pair-lock to the nominal exit.

**Executable price convention.** Long at ask (mid open + s/2), short at bid (mid open - s/2), modelled spread s per CSC costs.

**Holding period and exit.** Time exit at 18:00 New York on the 10th valid trading day after the entry day (CSC closure-delayed exit if closed). Catastrophic stop at 2.0 x ATR14 from Stage 2 onward; Stage 1 is stop-free.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at the decision instant; equal 1R risk per trade.

**Expected transaction costs.** Indicative round-trip spread cost, one full modelled spread in R units: about 0.006-0.013 R at the 5-day-sample p50 spreads and 0.022-0.140 R at the static snapshot (market-descriptive arithmetic with no signal involved; see ALPHA_EXECUTION_COST_EVIDENCE_PLAN.md). Financing over a 10-trading-day hold is of the order of 0.0015-0.008 R per calendar day for 1-4 percent annual differentials, in the direction of the carry (arithmetic, not measured) and is material relative to spread.

**Primary performance metric.** Stage 1: mean gross signed R at the 10-trading-day horizon. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing: matched random-timing benchmark (same pair, same direction, same calendar half-year).

**Secondary (descriptive) benchmark.** Descriptive only: the unthresholded sign of the 20-day return, fresh transitions of that sign, same horizon.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over signals of (gross R minus the benchmark expectation e_i) at the primary horizon, on the Stage 1-3 window 2021-12-05..2026-06-04; two-sided paired moving-block-bootstrap p-value (5-day blocks over calendar days, 10,000 resamples, seed 20261206), Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: 95% interval, variance-ratio effective sample size, block-length sensitivity (1, 2, 3, 5, 10, 20 days), Benjamini-Hochberg q (descriptive). 

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Decision-opportunity ceiling: about 940 Monday-Thursday decision days per pair in the Stage 1-3 window 2021-12-05..2026-06-04 (7 pairs); the realised signal count is an outcome of the rule and has not been computed.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the Stage 3 one-at-a-time sensitivity shows a negative net mean R at any predefined point.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `lookback_days` in [10, 20, 40]; `z_threshold` in [0.5, 1.0, 1.5]; `horizon_days` in [5, 10, 20]

**Prior exposure disclosure.** The programme previously examined canonical A3 (H4 trend-plus-pattern, 4-30 hour horizons) and a naive H1 MA20/50 trend benchmark and found no measurable edge over 2021-12-05..2026-06-04. That is research exposure to short-horizon trend-following behaviour in the same price history. This hypothesis uses daily bars and a multi-day horizon, a different measurement scale, but its outcomes are not independent of that history. All Stage 1-3 results will be labelled research-exposed. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Orientation only, listed from memory of the literature; must be verified against the primary sources before any claim relies on them. No performance figure is quoted.): Moskowitz, Ooi and Pedersen (2012), Time series momentum, Journal of Financial Economics; Menkhoff, Sarno, Schmeling and Schrimpf (2012), Currency momentum strategies, Journal of Financial Economics

## TC-2: Pullback continuation inside an established 60-day trend

*Family:* trend_continuation  |  *Version:* 1.0.0  |  *Convention:* CSC 1.0.0

**Hypothesised behaviour.** Within an established trend, a closing retracement of at least one ATR from the 5-day closing extreme is followed, over the next five trading days, by resumption of the trend, before costs.

**Economic rationale.** Persistent flows can retrace temporarily as short-term participants take profit or provide liquidity; if the underlying driver persists the retracement is transient and the trend resumes from a better price. The opposing hypothesis, that a retracement marks trend failure, is what the test can reject or support.

**Statistical rationale.** Conditioning on both trend strength and a retracement depth defines a narrow, interpretable event. Its incremental value over the trend state alone is measured by a named secondary benchmark.

**Expected to work when.** Strong trends with orderly pullbacks and persistent drivers.

**Expected to fail when.** Reversals, regime changes, event-driven shocks that end the trend; shallow trends that merely oscillate.

**Required data.** H1 mid candles aggregated to NY trading-day bars. Warm-up 61 trading days.

**Point-in-time availability.** Daily bars closed at the 17:00 New York decision instant only.

**Parameters (fixed before any data is examined).** `horizon_days` = 5, `pullback_depth_atr` = 1.0, `pullback_window_days` = 5, `sigma_window_days` = 60, `trend_lookback_days` = 60, `trend_z_threshold` = 1.0

**Signal construction.**

- z60_d = ln(C_d / C_{d-60}) / (sigma60_d * sqrt(60))
- Up-trend pullback depth: P_up_d = (max(C_{d-4..d}) - C_d) / ATR14_d; down-trend: P_dn_d = (C_d - min(C_{d-4..d})) / ATR14_d
- S_d = +1 if z60_d >= +1.0 and P_up_d >= 1.0; S_d = -1 if z60_d <= -1.0 and P_dn_d >= 1.0; otherwise 0
- Fires on fresh transitions per CSC; direction = S_d (the direction of the trend)

**Timeframe and cadence.** Daily bars; one decision per pair per trading day at 17:00 America/New_York, Monday to Thursday.

**Entry eligibility.** CSC entry rule and pair-lock.

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC.

**Holding period and exit.** Time exit at 18:00 New York on the 5th valid trading day after entry. Stop 2.0 x ATR14 from Stage 2.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at decision.

**Expected transaction costs.** Same spread arithmetic as TC-1 (about 0.006-0.013 R at p50; 0.022-0.140 R static). Financing over about five trading days; direction-dependent.

**Primary performance metric.** Stage 1: mean gross signed R at 5 trading days. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing (same pair, same direction, same half-year).

**Secondary (descriptive) benchmark.** Descriptive only: fresh entries of the 60-day trend state alone, without the pullback requirement.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over signals of (gross R minus the benchmark expectation e_i) at the primary horizon, on the Stage 1-3 window 2021-12-05..2026-06-04; two-sided paired moving-block-bootstrap p-value (5-day blocks over calendar days, 10,000 resamples, seed 20261206), Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: 95% interval, variance-ratio effective sample size, block-length sensitivity (1, 2, 3, 5, 10, 20 days), Benjamini-Hochberg q (descriptive). 

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 940 decision days per pair in the Stage 1-3 window after a 61-day warm-up; the joint trend-and-pullback event is expected to be rare, so INCONCLUSIVE_UNDERPOWERED is a real possibility and is an acceptable outcome.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the pullback condition does not add value over the trend-state-only secondary benchmark at Stage 1 in point estimate (descriptive flag, reported to management, not a rejection by itself).

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `trend_lookback_days` in [40, 60, 90]; `pullback_depth_atr` in [0.5, 1.0, 1.5]; `horizon_days` in [5, 10]

**Prior exposure disclosure.** The programme previously examined canonical A3 (H4 trend-plus-pattern, 4-30 hour horizons) and a naive H1 MA20/50 trend benchmark and found no measurable edge over 2021-12-05..2026-06-04. That is research exposure to short-horizon trend-following behaviour in the same price history. This hypothesis uses daily bars and a multi-day horizon, a different measurement scale, but its outcomes are not independent of that history. All Stage 1-3 results will be labelled research-exposed. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Orientation only, listed from memory of the literature; must be verified against the primary sources before any claim relies on them. No performance figure is quoted.): Moskowitz, Ooi and Pedersen (2012), Time series momentum, Journal of Financial Economics; Park and Irwin (2007), What do we know about the profitability of technical analysis?, Journal of Economic Surveys

## MR-1: Three-day overshoot reversal in non-trending conditions

*Family:* mean_reversion  |  *Version:* 1.0.0  |  *Convention:* CSC 1.0.0

**Hypothesised behaviour.** After an unusually large 3-day move in a pair that is not in a strong 60-day trend, the following five trading days earn a return opposite to the move on average, before costs.

**Economic rationale.** Short-horizon overshoots can arise from liquidity-demanding flows, stop cascades and temporary inventory imbalances in dealer markets; absent a persistent driver, prices tend to revert as liquidity providers are compensated. Evidence for short-horizon FX reversal is weaker and more mixed than for momentum, so the prior is low and the burden of proof is high.

**Statistical rationale.** The regime filter excludes the conditions in which continuation is expected (strong trends), so the hypothesis is a conditional statement rather than a contrarian bet against all moves. A single fixed horizon is tested; the unfiltered rule is a descriptive secondary benchmark.

**Expected to work when.** Range-bound, low-news regimes; liquidity-driven overshoots; mean-reverting rate expectations.

**Expected to fail when.** Trending regimes, scheduled-event and policy-driven moves that continue, intervention-free breakouts.

**Required data.** H1 mid candles aggregated to NY trading-day bars. Warm-up 61 trading days.

**Point-in-time availability.** Daily bars closed at the 17:00 New York decision instant only.

**Parameters (fixed before any data is examined).** `horizon_days` = 5, `move_lookback_days` = 3, `move_z_threshold` = 2.0, `regime_lookback_days` = 60, `regime_z_max` = 1.0, `sigma_window_days` = 60

**Signal construction.**

- z3_d = ln(C_d / C_{d-3}) / (sigma60_d * sqrt(3))
- z60_d = ln(C_d / C_{d-60}) / (sigma60_d * sqrt(60))
- S_d = -sign(z3_d) if |z3_d| >= 2.0 and |z60_d| < 1.0; otherwise S_d = 0
- Fires on fresh transitions per CSC; direction = S_d (opposite to the 3-day move)

**Timeframe and cadence.** Daily bars; decision at 17:00 America/New_York, Monday to Thursday.

**Entry eligibility.** CSC entry rule and pair-lock.

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC.

**Holding period and exit.** Time exit at 18:00 New York on the 5th valid trading day after entry. Stop 2.0 x ATR14 from Stage 2.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at decision.

**Expected transaction costs.** Same spread arithmetic as TC-1; a 5-day hold carries financing of the order of 0.0015-0.008 R per calendar day depending on the rate differential and direction (arithmetic, not measured).

**Primary performance metric.** Stage 1: mean gross signed R at 5 trading days. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing (same pair, same direction, same half-year).

**Secondary (descriptive) benchmark.** Descriptive only: the same contrarian rule without the regime filter.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over signals of (gross R minus the benchmark expectation e_i) at the primary horizon, on the Stage 1-3 window 2021-12-05..2026-06-04; two-sided paired moving-block-bootstrap p-value (5-day blocks over calendar days, 10,000 resamples, seed 20261206), Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: 95% interval, variance-ratio effective sample size, block-length sensitivity (1, 2, 3, 5, 10, 20 days), Benjamini-Hochberg q (descriptive). 

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 940 decision days per pair in the Stage 1-3 window; a 2-sigma three-day move inside a weak-trend regime is expected to be uncommon, so underpowered outcomes are plausible and acceptable.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if Stage 3 shows concentration (more than 40 percent of net R in one pair), which would indicate a pair-specific artefact rather than a market behaviour.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `move_z_threshold` in [1.5, 2.0, 2.5]; `regime_z_max` in [0.5, 1.0, 1.5]; `horizon_days` in [5, 10]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Orientation only, listed from memory of the literature; must be verified against the primary sources before any claim relies on them. No performance figure is quoted.): Evidence on short-horizon FX reversal is mixed; no specific citation is relied upon.

## VB-1: Compression-to-breakout (20-day channel after range contraction)

*Family:* volatility_compression_breakout  |  *Version:* 1.0.0  |  *Convention:* CSC 1.0.0

**Hypothesised behaviour.** A close beyond the prior 20-day high or low that follows a period of unusually low short-term volatility relative to longer-term volatility is followed, over ten trading days, by continuation in the breakout direction on average, before costs.

**Economic rationale.** Volatility clusters and alternates between contraction and expansion. A contraction can indicate balanced positioning and accumulating orders; a decisive break can release stops and trigger directional flows. The channel-breakout form is the classic technical rule; evidence on its profitability in FX is mixed and has been reported to decline over time.

**Statistical rationale.** The compression condition is defined by a trailing percentile of the pair's own volatility ratio, so it is point-in-time and scale-free. The unconditional breakout is a descriptive secondary benchmark, which isolates the incremental value of the compression filter.

**Expected to work when.** Transitions from quiet to directional regimes, post-consolidation breaks with follow-through.

**Expected to fail when.** False breakouts in range-bound markets, event spikes that revert, thin holiday liquidity.

**Required data.** H1 mid candles aggregated to NY trading-day bars. Warm-up 181 trading days (60-day ATR plus 120-day percentile window plus lookbacks).

**Point-in-time availability.** Daily bars closed at the 17:00 New York decision instant; percentile windows exclude the current day's ratio.

**Parameters (fixed before any data is examined).** `atr_long_days` = 60, `atr_short_days` = 10, `channel_days` = 20, `compression_memory_days` = 3, `compression_percentile` = 0.2, `horizon_days` = 10, `percentile_window_days` = 120

**Signal construction.**

- rho_d = ATR_10,d / ATR_60,d
- K_d = 1 if the number of i in {1..120} with rho_{d-i} < rho_d is at most 24 (rho_d lies in the lowest 20 percent of its trailing 120 values, excluding d); else 0
- Compressed(d) = max(K_{d-1}, K_{d-2}, K_{d-3})
- S_d = +1 if Compressed(d) and C_d > max(H_{d-20..d-1}); S_d = -1 if Compressed(d) and C_d < min(L_{d-20..d-1}); otherwise 0
- Fires on fresh transitions per CSC; direction = S_d

**Timeframe and cadence.** Daily bars; decision at 17:00 America/New_York, Monday to Thursday.

**Entry eligibility.** CSC entry rule and pair-lock.

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC. Breakout days may have wider spreads; the p95 stress is the relevant sensitivity.

**Holding period and exit.** Time exit at 18:00 New York on the 10th valid trading day after entry. Stop 2.0 x ATR14 from Stage 2.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at decision.

**Expected transaction costs.** Same spread arithmetic as TC-1; financing over a 10-trading-day hold is material relative to spread (direction-dependent).

**Primary performance metric.** Stage 1: mean gross signed R at 10 trading days. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing (same pair, same direction, same half-year).

**Secondary (descriptive) benchmark.** Descriptive only: 20-day channel breakouts without the compression condition.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over signals of (gross R minus the benchmark expectation e_i) at the primary horizon, on the Stage 1-3 window 2021-12-05..2026-06-04; two-sided paired moving-block-bootstrap p-value (5-day blocks over calendar days, 10,000 resamples, seed 20261206), Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: 95% interval, variance-ratio effective sample size, block-length sensitivity (1, 2, 3, 5, 10, 20 days), Benjamini-Hochberg q (descriptive). 

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 940 decision days per pair in the Stage 1-3 window after a 181-day warm-up; compression followed by a breakout is expected to be uncommon, so underpowered outcomes are plausible and acceptable.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if Stage 3 shows the effect confined to one calendar year (no informative fold other than one positive).

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `channel_days` in [10, 20, 40]; `compression_percentile` in [0.1, 0.2, 0.3]; `horizon_days` in [5, 10, 20]

**Prior exposure disclosure.** The programme previously examined canonical A3 (H4 trend-plus-pattern, 4-30 hour horizons) and a naive H1 MA20/50 trend benchmark and found no measurable edge over 2021-12-05..2026-06-04. That is research exposure to short-horizon trend-following behaviour in the same price history. This hypothesis uses daily bars and a multi-day horizon, a different measurement scale, but its outcomes are not independent of that history. All Stage 1-3 results will be labelled research-exposed. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Orientation only, listed from memory of the literature; must be verified against the primary sources before any claim relies on them. No performance figure is quoted.): Park and Irwin (2007), Journal of Economic Surveys; Neely, Weller and Ulrich (2009), The adaptive markets hypothesis: evidence from the foreign exchange market, Journal of Financial and Quantitative Analysis

## VB-2: Range-expansion thrust closing at the day's extreme

*Family:* volatility_compression_breakout  |  *Version:* 1.0.0  |  *Convention:* CSC 1.0.0

**Hypothesised behaviour.** A trading day whose true range is at least 1.5 times the prior 20-day average and which closes in the top or bottom 20 percent of its range is followed, over five trading days, by continuation in the direction of the close, before costs.

**Economic rationale.** Large-range days that close at an extreme are consistent with one-sided information-driven or order-driven flow; delayed absorption by the wider market and herding can produce follow-through. The opposing view, that such days are exhaustion events that reverse, is equally testable and is the reason the test is two-sided.

**Statistical rationale.** The event is defined entirely by the day's own range statistics relative to a prior baseline that excludes the day, so it is point-in-time and scale-free.

**Expected to work when.** News- or policy-driven repricings that continue as positioning adjusts.

**Expected to fail when.** Exhaustion spikes, intervention or stop-run reversals, thin-liquidity holiday sessions.

**Required data.** H1 mid candles aggregated to NY trading-day bars. Warm-up 21 trading days.

**Point-in-time availability.** Daily bars closed at the 17:00 New York decision instant; the baseline ATR excludes the current day.

**Parameters (fixed before any data is examined).** `atr_baseline_days` = 20, `clv_extreme` = 0.8, `expansion_multiple` = 1.5, `horizon_days` = 5

**Signal construction.**

- E_d = 1 if TR_d >= 1.5 * ATR_20,{d-1} (the baseline uses days d-20..d-1 only)
- CLV_d = (C_d - L_d) / (H_d - L_d), defined when H_d > L_d
- S_d = +1 if E_d and CLV_d >= 0.80; S_d = -1 if E_d and CLV_d <= 0.20; otherwise 0
- Fires on fresh transitions per CSC; direction = S_d

**Timeframe and cadence.** Daily bars; decision at 17:00 America/New_York, Monday to Thursday.

**Entry eligibility.** CSC entry rule and pair-lock.

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC; high-volatility days may carry wider spreads and are an explicit stress target in the WP23 acquisition plan.

**Holding period and exit.** Time exit at 18:00 New York on the 5th valid trading day after entry. Stop 2.0 x ATR14 from Stage 2.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at decision (the ATR14 includes the expansion day itself).

**Expected transaction costs.** Same spread arithmetic as TC-1; stressed spreads on high-volatility days are the main uncertainty.

**Primary performance metric.** Stage 1: mean gross signed R at 5 trading days. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing (same pair, same direction, same half-year).

**Secondary (descriptive) benchmark.** Descriptive only: sign of the day's close-to-close return on expansion days without the close-location condition.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over signals of (gross R minus the benchmark expectation e_i) at the primary horizon, on the Stage 1-3 window 2021-12-05..2026-06-04; two-sided paired moving-block-bootstrap p-value (5-day blocks over calendar days, 10,000 resamples, seed 20261206), Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: 95% interval, variance-ratio effective sample size, block-length sensitivity (1, 2, 3, 5, 10, 20 days), Benjamini-Hochberg q (descriptive). 

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 940 decision days per pair in the Stage 1-3 window; expansion days with extreme closes are expected to be uncommon.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the effect is confined to a single pair at Stage 3.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `expansion_multiple` in [1.25, 1.5, 2.0]; `clv_extreme` in [0.7, 0.8, 0.9]; `horizon_days` in [5, 10]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Orientation only, listed from memory of the literature; must be verified against the primary sources before any claim relies on them. No performance figure is quoted.): No specific citation is relied upon; the rule is a standard range-expansion definition.

## RS-1: Weekly cross-sectional currency momentum on USD legs

*Family:* relative_currency_strength  |  *Version:* 1.0.0  |  *Convention:* CSC 1.0.0

**Hypothesised behaviour.** Over the following five trading days, the currency with the strongest trailing 20-day performance against the equal-weight eight-currency basket outperforms the USD, and the currency with the weakest underperforms it, before costs.

**Economic rationale.** Cross-sectional currency momentum is described in the literature as a return premium for buying recent winners and selling recent losers, attributed to gradual information diffusion and slow-moving macro adjustment. With only seven USD pairs stored, the strength ranking can be built, but the trades are executable only against the USD; this is an acknowledged limitation and the reason a second relative-strength hypothesis is not proposed.

**Statistical rationale.** Ranking against the basket removes the common USD factor from the selection (but not from the executed USD legs), and the same-date cross-sectional benchmark controls the date-level USD factor in the test.

**Expected to work when.** Multi-week dispersion across currencies driven by diverging policy and growth.

**Expected to fail when.** USD-dominated, one-factor markets in which all legs move together; abrupt rotation or risk-off reversals.

**Required data.** H1 mid candles of all seven pairs aggregated to NY trading-day bars; no cross rates are used. Warm-up 21 trading days.

**Point-in-time availability.** All seven daily bars closed at the Monday 17:00 New York decision instant.

**Parameters (fixed before any data is examined).** `decision_weekday` = Monday, `horizon_days` = 5, `legs_per_side` = 1, `lookback_days` = 20

**Signal construction.**

- q_c,d = u_c * ln(C^pair(c)_d / C^pair(c)_{d-20}), with u_c = +1 for EURUSD, GBPUSD, AUDUSD, NZDUSD (currency is the base) and u_c = -1 for USDJPY, USDCHF, USDCAD; q_USD,d = 0
- qbar_d = (1/8) * sum over the 8 currencies of q_c,d ; strength S_c,d = q_c,d - qbar_d
- c_max = argmax S_c,d and c_min = argmin S_c,d (ties broken alphabetically)
- Legs: if c_max != USD, buy c_max against USD (buy EURUSD / GBPUSD / AUDUSD / NZDUSD or sell USDJPY / USDCHF / USDCAD); if c_min != USD, sell c_min against USD; if USD is c_max or c_min, only the other leg is traded

**Timeframe and cadence.** One decision per week at Monday 17:00 America/New_York (skipped if Monday is not a valid trading day).

**Entry eligibility.** CSC entry rule at Monday 18:00 New York; a leg re-selected in consecutive weeks is closed and re-opened (no netting; costs charged twice); pair-lock to nominal exit applies.

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC.

**Holding period and exit.** Time exit at 18:00 New York on the 5th valid trading day after entry (the following Monday). Stop 2.0 x ATR14 per leg from Stage 2.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 per leg at the decision instant; legs are separate trades with equal risk. Leg correlation is reported through the concentration measures.

**Expected transaction costs.** Same per-leg spread arithmetic as TC-1; two legs per week double the per-week cost; financing over five trading days is direction-dependent.

**Primary performance metric.** Stage 1: mean gross signed R per leg at 5 trading days. Stage 2: net profit factor and net mean R per leg.

**Primary comparison benchmark.** E_cross_section: same decision date, same leg direction, pair drawn from the other six USD pairs.

**Secondary (descriptive) benchmark.** Descriptive only: each USD pair traded weekly in the direction of the sign of its own 20-day return, with no ranking.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over signals of (gross R minus the benchmark expectation e_i) at the primary horizon, on the Stage 1-3 window 2021-12-05..2026-06-04; two-sided paired moving-block-bootstrap p-value (5-day blocks over calendar days, 10,000 resamples, seed 20261206), Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: 95% interval, variance-ratio effective sample size, block-length sensitivity (1, 2, 3, 5, 10, 20 days), Benjamini-Hochberg q (descriptive). Legs on the same date are dependent; the calendar-day block bootstrap treats them as one cluster.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 235 Monday decisions times at most 2 legs, i.e. at most about 470 legs in the Stage 1-3 window; effective sample size will be materially smaller because legs on a date share the USD factor.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if more than 50 percent of the gross effect is explained by a single currency at Stage 3.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `lookback_days` in [10, 20, 40]; `legs_per_side` in [1, 2]; `horizon_days` in [5, 10]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Orientation only, listed from memory of the literature; must be verified against the primary sources before any claim relies on them. No performance figure is quoted.): Menkhoff, Sarno, Schmeling and Schrimpf (2012), Currency momentum strategies, Journal of Financial Economics; Asness, Moskowitz and Pedersen (2013), Value and momentum everywhere, Journal of Finance

## SS-1: European-hours depreciation of EUR, GBP and CHF against USD

*Family:* session_behaviour  |  *Version:* 1.0.0  |  *Convention:* CSC 1.0.0

**Hypothesised behaviour.** During the five hours from 08:00 to 13:00 London time, EUR, GBP and CHF depreciate against the USD on average relative to other equally long windows in the same trading day, before costs.

**Economic rationale.** Intraday FX return patterns related to local trading hours have been documented: a currency tends to depreciate during its own home-market hours and appreciate during foreign hours, attributed to the timing of customer flows. The effect is reported to be small in size; the cost arithmetic makes success unlikely, and this hypothesis is included mainly to eliminate a plausible session story cheaply at Stage 1.

**Statistical rationale.** Because the direction is fixed in calendar time rather than signalled, the correct null is other windows of equal length in the same day (a placebo-window benchmark), not zero: a fixed-direction USD trend over 2021-2026 would otherwise be mistaken for a session effect.

**Expected to work when.** Persistent home-hours customer flow; stable intraday seasonality.

**Expected to fail when.** Event-driven sessions, USD-trend-dominated days, DST-mismatch weeks that shift the London/New York overlap, thin holiday sessions.

**Required data.** H1 mid candles for EURUSD, GBPUSD, USDCHF. No daily-warm-up beyond the 14-day ATR used for R.

**Point-in-time availability.** The schedule is fixed in advance and uses no market information; R uses ATR14 of the most recent closed NY trading day.

**Parameters (fixed before any data is examined).** `directions` = {'EURUSD': 'short', 'GBPUSD': 'short', 'USDCHF': 'long'}, `hold_hours` = 5, `pairs` = ['EURUSD', 'GBPUSD', 'USDCHF'], `window_end_london` = 13:00, `window_start_london` = 08:00

**Signal construction.**

- No signal: each Monday-Friday trading day, enter the stated direction at the open of the H1 bar starting 08:00 Europe/London and exit at the open of the H1 bar starting 13:00 Europe/London
- Direction: short EURUSD, short GBPUSD, long USDCHF (i.e. short the European home currency against USD in every case)

**Timeframe and cadence.** H1 bars; one trade per pair per Monday-Friday trading day at the scheduled London times.

**Entry eligibility.** Scheduled entry bar must exist (open within 60 s of 08:00 London) else missed_entry; no added 60-minute buffer because the schedule is known in advance; one trade per pair per day.

**Executable price convention.** Short at bid, long at ask at the scheduled open, modelled spread per CSC. Opening-hour spread is the key cost uncertainty.

**Holding period and exit.** Time exit at the open of the H1 bar starting 13:00 London time (5 hours). Stop 2.0 x ATR14 from Stage 2 (not expected to be reached intraday).

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 of the most recent closed NY trading day; the expected move in a 5-hour window is a small fraction of 1R.

**Expected transaction costs.** One full modelled spread per round trip, about 0.006-0.013 R at p50 spreads (0.022-0.140 R static); negligible financing (intraday, no roll). Because the expected gross effect is small in R, cost dominance is the principal risk.

**Primary performance metric.** Stage 1: mean gross signed R of the 5-hour window. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_placebo_window: mean signed R of the 9 admissible same-length windows of the same pair and direction in the same NY trading day (start hours 23:00, 00:00, 01:00, 02:00, 03:00, 13:00, 14:00, 15:00, 16:00 London).

**Secondary (descriptive) benchmark.** Descriptive only: the same windows with the opposite direction.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over signals of (gross R minus the benchmark expectation e_i) at the primary horizon, on the Stage 1-3 window 2021-12-05..2026-06-04; two-sided paired moving-block-bootstrap p-value (5-day blocks over calendar days, 10,000 resamples, seed 20261206), Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: 95% interval, variance-ratio effective sample size, block-length sensitivity (1, 2, 3, 5, 10, 20 days), Benjamini-Hochberg q (descriptive). Pairs on the same day share the USD factor; the calendar-day block bootstrap treats them as one cluster.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: 3 pairs x about 1,170 trading days = about 3,500 windows; the effective sample size is far smaller because the three pairs and adjacent days are dependent.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the Stage 1 effect depends on a single pair, or if it does not exceed the mean modelled round-trip cost (REJECT_BELOW_COST).

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `window_start_london` in ['07:00', '08:00', '09:00']; `hold_hours` in [3, 5, 7]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Orientation only, listed from memory of the literature; must be verified against the primary sources before any claim relies on them. No performance figure is quoted.): Breedon and Ranaldo (2013), Intraday patterns in FX returns and order flow, Journal of Money, Credit and Banking; Andersen and Bollerslev (1997), Intraday periodicity and volatility persistence in financial markets, Journal of Empirical Finance

## SS-2: European-morning direction continues into New York hours

*Family:* session_behaviour  |  *Version:* 1.0.0  |  *Convention:* CSC 1.0.0

**Hypothesised behaviour.** When a pair has moved at least half an ATR between 08:00 and 13:00 London time, it continues in the same direction over the following six hours (14:00-20:00 London) on average, before costs.

**Economic rationale.** Intraday momentum, in which an early-session return predicts a later-session return in the same direction, has been documented in equity index markets and attributed to information arrival, delayed reaction and rebalancing. Whether an analogue exists in FX at these windows is untested here; the economic prior is low-to-moderate.

**Statistical rationale.** Direction is the only information in the signal, so the correct null is no relation between morning direction and later return: the direction-permutation benchmark permutes direction labels within pair and half-year strata, which controls for pair drift and day-level volatility.

**Expected to work when.** Days with sustained news flow or order imbalance that persists into the US session.

**Expected to fail when.** Morning moves that reverse at the US open or on scheduled US releases; thin or holiday sessions; DST-mismatch weeks.

**Required data.** H1 mid candles of the pair; ATR14 of the most recent closed NY trading day.

**Point-in-time availability.** Formation uses the open of the 08:00 London H1 bar and the close of the 12:00-13:00 London H1 bar (end 13:00, known at the decision instant); entry 60 minutes later.

**Parameters (fixed before any data is examined).** `entry_london` = 14:00, `formation_end_london` = 13:00, `formation_start_london` = 08:00, `hold_hours` = 6, `threshold_atr` = 0.5

**Signal construction.**

- m = P_end - P_start, with P_start = open of the H1 bar [08:00, 09:00) London and P_end = close of the H1 bar [12:00, 13:00) London
- Fire if |m| >= 0.5 * ATR14 (ATR14 of the most recent closed NY trading day); direction = sign(m)

**Timeframe and cadence.** H1 bars; decision instant 13:00 Europe/London each Monday-Friday trading day; at most one trade per pair per day.

**Entry eligibility.** CSC entry rule: H1 bar opening at 14:00 London (decision + 60 minutes) within 60 s, else missed_entry.

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC; US-morning spread widening around scheduled releases is a stress target.

**Holding period and exit.** Time exit at the open of the H1 bar starting 20:00 London time (6 hours, 15:00 New York, before the rollover buffer). Stop 2.0 x ATR14 from Stage 2.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 of the most recent closed NY trading day.

**Expected transaction costs.** One full modelled spread per round trip, about 0.006-0.013 R at p50 (0.022-0.140 R static); no financing (closed before the roll). Cost dominance is the principal risk.

**Primary performance metric.** Stage 1: mean gross signed R of the 6-hour window. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_permutation: direction permuted within pair x half-year strata, K = 200 permutations.

**Secondary (descriptive) benchmark.** Descriptive only: the same rule with no threshold (always trade the sign of m).

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over signals of (gross R minus the benchmark expectation e_i) at the primary horizon, on the Stage 1-3 window 2021-12-05..2026-06-04; two-sided paired moving-block-bootstrap p-value (5-day blocks over calendar days, 10,000 resamples, seed 20261206), Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: 95% interval, variance-ratio effective sample size, block-length sensitivity (1, 2, 3, 5, 10, 20 days), Benjamini-Hochberg q (descriptive). Pairs on the same day share the USD factor; the calendar-day block bootstrap treats them as one cluster.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: 7 pairs x about 1,170 days = about 8,200 decision opportunities; the threshold is expected to retain a minority; effective sample size is limited by cross-pair dependence.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the effect is confined to the days of scheduled US releases (a calendar artefact), assessed descriptively at Stage 3 only if a calendar source is approved.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `threshold_atr` in [0.3, 0.5, 0.8]; `hold_hours` in [4, 6, 7]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Orientation only, listed from memory of the literature; must be verified against the primary sources before any claim relies on them. No performance figure is quoted.): Gao, Han, Li and Zhou (2018), Market intraday momentum, Journal of Financial Economics (equity markets, cited for the mechanism only); Breedon and Ranaldo (2013), Journal of Money, Credit and Banking

