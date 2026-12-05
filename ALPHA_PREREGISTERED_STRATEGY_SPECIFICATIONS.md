# Project Alpha Phase 4: Pre-registered Strategy Specifications (version 1.1.0, Gate F submission)

**Version 1.1.0** applies the Gate E conditional-approval amendments to version 1.0.0 (retained unmodified as superseded evidence); hypotheses, signal rules and parameters are unchanged. **No Phase 4 hypothesis has been run on real market data**, optimised, or run on prospective data; Stage 0 executed them on synthetic fixtures only. Every value below is a conventional unit stated with its rationale. This document is generated from the hashed JSON files in `alpha_phase0a/phase4_specs/` by `alpha_phase0a/spec_registry.py --render`; the JSON files are the normative source and their SHA-256 values are in `ALPHA_SPECIFICATION_MANIFEST.md`. The specifications bind only after Gate F acceptance and Gate G authorisation; any later change requires a new version and a new hash.

## Index

| ID | Family | Name | Primary horizon / window | File SHA-256 (first 16) |
|---|---|---|---|---|
| TC-1 | trend_continuation | Volatility-scaled 20-day time-series momentum | 10 trading days | `8b08569081774e6d` |
| TC-2 | trend_continuation | Pullback continuation inside an established 60-day trend | 5 trading days | `d25bd297bd0fbd73` |
| MR-1 | mean_reversion | Three-day overshoot reversal in non-trending conditions | 5 trading days | `79b23d0e3586f8c5` |
| VB-1 | volatility_compression_breakout | Compression-to-breakout (20-day channel after range contraction) | 10 trading days | `2734c3afd0b91a2a` |
| VB-2 | volatility_compression_breakout | Range-expansion thrust closing at the day's extreme | 5 trading days | `ea1e0c4eb4843606` |
| RS-1 | relative_currency_strength | Weekly cross-sectional currency momentum on USD legs | 5 trading days | `6345cca8a14558c7` |
| SS-1 | session_behaviour | European-hours depreciation of EUR, GBP and CHF against USD | 5 hours | `c1e318952d058586` |
| SS-2 | session_behaviour | European-morning direction continues into New York hours | 6 hours | `677cc0f5bafa72cf` |

Shared conventions: `csc_v1.1.0.json` (SHA-256 `ecb98af12d8c0cfaf19b0105c636cdce3f423b70c154fe94aab5426259cc12df`). Every hypothesis below inherits the CSC exactly as written there; section 0 summarises the CSC for the reader's convenience; the JSON file is normative.

## 0. Common Specification Conventions (CSC) summary

### CSC: clocks

- **daily_bar**: O_d = open of the first H1 bar of the day, H_d / L_d = max high / min low of its H1 bars, C_d = close of its last H1 bar (the bar ending at 17:00 New York).
- **daily_bar_validity**: Expected session = 24 hourly slots from day start. COMPLETE = 24/24 present. HOLIDAY_SHORTENED / HOLIDAY_CLOSED = every missing slot belongs to a run of >= 6 consecutive slots absent in ALL seven pairs on a label listed in holiday_calendar_v1.json (HOLIDAY_CLOSED: all 24 slots; the label is then not a trading day). INVALID_DATA_LOSS = any other missing slot; the day stays in the index with NaN OHLC and any lookback window containing it yields no signal (not imputed, not skipped). A day with only some bars (for example 12) is not valid merely because of its count. The calendar (7 labels, derived from slot presence only inside the Stage 1-3 window) does not extend beyond 2026-06-04; unlisted closures are INVALID until a calendar version is approved. Three further holiday-adjacent days with staggered pair reopenings are INVALID (conservative).
- **decision_instant_daily**: t_d = 17:00 America/New_York at the end of trading day d. Daily-family decisions are taken only when t_d falls on Monday, Tuesday, Wednesday or Thursday (the exit/entry clock then never lands on a Friday-close closure when horizons are multiples of 5 trading days).
- **dst_mismatch_weeks**: Weeks in which London and New York are not 5 hours apart (about three weeks in March and one in October-November) are detected from the instants; trades are flagged dst_mismatch_week and reported with and without them.
- **local_time_zones**: london = Europe/London; new_york = America/New_York
- **scheduling**: Scheduled instants are computed from the calendar only (weekday dates minus calendar closed-all-day labels); they never depend on whether market data exist or are valid.
- **trading_day**: NY trading day: 17:00 America/New_York to the next 17:00 America/New_York, labelled by the date of its end. Monday-Friday labels only. Validity is decided per pair by daily_bar_validity, never by a bar-count threshold.

### CSC: indicators

- **atr**: ATR_n,d = (1/n) * sum_{i=0}^{n-1} TR_{d-i}  (simple mean; n = 14 unless stated)
- **return**: r_d = ln(C_d / C_{d-1})
- **sigma60**: sigma60_d = sample standard deviation (ddof = 1) of r_{d-59}, ..., r_d
- **true_range**: TR_d = max(H_d - L_d, |H_d - C_{d-1}|, |L_d - C_{d-1}|)
- **warm_up**: A signal requires every lookback it uses to be fully populated; otherwise the day is a warm-up day with no signal (not an error, not imputed).

### CSC: state_and_fresh_signals

- **fresh**: A signal fires at decision day d only if S_d != 0, S_{d-1} is computable and S_d != S_{d-1} (a transition into a long or short state). A persisting state, or an undefined previous state, fires nothing. S_{d-1} is evaluated on the data truncated at d-1.
- **state**: Each daily rule defines a state S_d in {-1, 0, +1}, computed on every valid trading day (including Fridays).

### CSC: entry

- **calendar_rule_strategies**: A strategy whose schedule is fixed in advance and uses no signal information (SS-1) enters at the scheduled bar open with no added buffer.
- **execution_price**: Long entries execute at ask = mid_open + s/2; short entries at bid = mid_open - s/2, with s the modelled spread (cost model below).
- **latency_buffer_minutes**: 60
- **missed_entry**: No real H1 bar within 60 s of the entry target AND the target inside the weekly closure or an explained holiday closure run (affirmative evidence). Without such evidence the outcome is UNRESOLVED_ENTRY_GAP (data loss), which counts against outcome coverage.
- **rollover_avoidance**: The 17:00 New York rollover bar is never an entry bar for the daily families.
- **rule**: Entry target instant = decision instant + 60 minutes (covers scanner latency; the observed scanner logged real signals 27.5 s to 20.8 min after the bar close). The entry bar is the H1 bar opening at exactly that instant (tolerance 60 s). If no such real bar exists the signal is missed_entry: excluded from performance and reported as a miss rate; no price is created.

### CSC: exit

- **closure_delayed_exit**: Only if the target instant is inside the weekly closure or an explained holiday closure run AND every expected hourly slot from the target to the first real traded H1 open (within 96 hours) is closure-explained. The exit price is that first real open. Otherwise UNRESOLVED_EXIT_GAP (unexplained gap) or UNRESOLVED_EXIT_NO_BAR (no real bar within 96 hours). No price is carried forward, interpolated or manufactured.
- **freshness**: An exit price older than 120 seconds relative to the target instant is not accepted.
- **no_target**: No profit target exists in any Phase 4 specification, so there is no stop/target ordering ambiguity.
- **stop**: Catastrophic protective stop at D = 2.0 x ATR14 (price distance from entry mid). Evaluated on every H1 bar after entry: the stop triggers when the executable-side price (bid for longs, ask for shorts, modelled as mid -/+ s/2 of that bar) reaches the stop level. Fill at the stop level, or at the bar's executable-side open if that open is already beyond the stop (gap). There is no profit target. Stage 1 is stop-free by definition.
- **time_exit**: Scheduled exit target = same clock time (18:00 New York for daily families) on the N-th valid trading day after the entry day, N in {5, 10}. For hour-based windows the target is entry + the stated hours. Exit executes at the open of the H1 bar at the target instant, long exits at bid = mid - s/2, short exits at ask = mid + s/2.

### CSC: position_rules

- **one_trade_per_signal**: Each fired signal is one trade sized at 1R risk; no pyramiding, scaling or reversal.
- **pair_lock**: A pair accepts a new signal only if no earlier ACCEPTED signal of that pair has a nominal exit instant after the new signal's entry instant. The lock depends only on signals and nominal schedules (clarification C-1), so Stage 1 (stop-free) and Stage 2 (stops) and the benchmarks see identical populations.

### CSC: risk_normalisation

- **R_unit**: D = 2.0 x ATR14 (price units), a NOMINAL distance anchored at the entry mid price; ATR14 of the decision day (daily families) or of the most recent closed NY trading day (intraday hypotheses). 1R = D.
- **executable_stop_distance**: Entry to stop = D + s/2 for the entry spread s, because the half-spread is already in the executable entry price; the stop level is mid_entry -/+ D adjusted by the executable side (long: stop on the bid side). Spread is therefore charged once, in executable prices.
- **gross_R**: direction x (exit mid - entry mid) / D (Stage 1; no spread, slippage, financing or stop).
- **net_R**: Stage 2 onward: executable prices, primary slippage, financing; Stage 2 results carry an evidence-grade label.
- **separate_line_items**: entry slippage; spread paid at exit; gap excess (fill beyond the stop level); financing. Each is reported separately in R; none is hidden inside D.

### CSC: costs

- **calibration_window_restriction**: Cost calibration reads are restricted to the authorised evidence windows (boundaries.assert_read_allowed); the existing 5-day sample remains a scenario input only.
- **evidence_grades**: OBSERVED_BID_ASK; MODELLED_SESSION_MEDIAN; MODELLED_SNAPSHOT
- **financing**: Daily financing at each 17:00 New York roll the position is open, with the Wednesday roll counted as three days (standard spot value-date convention, to be verified against provider documentation). Proxy rate = (policy-rate differential of the two currencies, FRED short-rate series as in carry_system/fred_rates.py) plus a provider markup sensitivity of 0, 1 and 2 percent per annum. Reported separately from spread cost.
- **five_day_sample_limitation**: The existing observed spread distribution is a 5-day sample (2026-11-29..12-04). It is a scenario input, never evidence of five-year execution costs.
- **primary_financing**: rule = policy-rate differential plus 1 percent per annum markup on every position, adverse to both long and short, daily at the 17:00 New York roll, Wednesday roll counted as 3 days; sensitivities_markup_percent = [0, 2]; status = MODELLED PROXY; never presented as observed broker financing; verification_required_before_use = ['historical rate source and point-in-time availability (publication lag)', 'currency orientation and long/short sign', 'applicable rollover calendar and holiday handling', 'provider conventions and day-count']
- **primary_slippage_fraction_of_spread**: 0.5
- **primary_stage2**: Per pair and session bucket (Asia, London, London-NY overlap, NY afternoon, rollover) median of acquired bid/ask H1 open spreads, if the WP23 acquisition is approved. If it is not approved the primary is the static snapshot in src/spreads.py (conservative) and Stage 2 results are labelled PROVISIONAL.
- **provisional_rule**: Stage 2 results are labelled PROVISIONAL unless the spread grade is OBSERVED_BID_ASK.
- **slippage_scenarios_fraction_of_spread**: 0.0; 0.5; 1.0
- **stress**: p95 of the same session-bucket distribution; static snapshot in src/spreads.py; 1.5 x primary

### CSC: inference

- **block_rule**: L = max(5, ceil(1.4 x H_trading_days)) calendar days; H = horizon_days (5 -> 7, 10 -> 14), intraday -> 5
- **ci_level**: 0.95
- **degenerate_cases**: constant_differences = DEGENERATE_CONSTANT; n_lt_5 = INSUFFICIENT_N; span_lt_2L = SPAN_SHORT_FOR_BLOCK (flag); zero_bootstrap_variance = DEGENERATE_NO_BOOTSTRAP_VARIANCE
- **effective_sample_size**: ESS = s_d^2 / Var_bootstrap(mean d); distinct from the number of signals and of day clusters.
- **equivalence**: No equivalence claim is made from non-significance.
- **family_wise_correction**: Holm over the 8 primary comparisons (un-run members count as p = 1); Benjamini-Hochberg q descriptive.
- **fragile_rule**: PASS_FRAGILE if raw p at 2L or 3L is >= 0.05 or undefined
- **legacy_note**: The Phase 3 percentile-interval p-value is not used as a test statistic in Phase 4.
- **monte_carlo_error**: benchmark_mc_se = sqrt(sum var_i / K) / n; flagged MC_NOISE_MATERIAL if its variance share of the bootstrap variance exceeds 0.05
- **primary_block_days_by_horizon**: 10 = 14; 5 = 7; intraday = 5
- **resamples**: 10000
- **seed**: 20261206
- **sensitivity_block_days**: 1, 2, 3, 5, 10, 20, L, 2L, 3L
- **test**: Null-centred paired circular moving-block bootstrap over calendar days (pooled across pairs); p = (1 + #{|T*c| >= |dbar|}) / (B + 1); percentile CI from the uncentred distribution; never an overlap of marginal intervals.

### CSC: benchmarks

- **E_cross_section**: Same-decision-date benchmark for relative-strength legs: K = 100 draws of one of the other six USD pairs, same USD-relative orientation (clarification C-2), valued with that pair's own R unit; at least 3 of the 6 must be resolved.
- **E_permutation**: Direction-permutation benchmark: within pair x calendar half-year strata, signal directions are randomly permuted across the signal days, K = 200 permutations; the benchmark value is the mean over permutations. Strata with fewer than 5 signals have no benchmark (counts against benchmark coverage).
- **E_placebo_window**: Deterministic placebo windows for fixed calendar windows: mean signed R, same pair, same direction, same duration, same trading day, over every admissible window = start slot >= 18:00 New York, end <= 16:00 New York, not overlapping the test window. Evaluated from actual instants: 9 windows in normal and in mismatch weeks for SS-1; at least half must have both prices.
- **E_timing**: Matched random-timing benchmark. For each signal, draw K = 100 random decision days of the same pair, same direction, same calendar half-year, satisfying the same eligibility, entry, exit and pair-lock-free rules (draws are not pair-locked); benchmark value e_i is the mean signed R of the draws. The signal's own decision day and every candidate day within ceil((direction_lookback + horizon) x 7/5) calendar days before it are excluded from the pool (clarification C-6); the pool must hold at least 20 resolved days. Draws use rng = default_rng([seed, crc32(signal_id)]).
- **naive_secondary**: Each specification names one secondary naive rule reported descriptively; it is never part of the primary family.

### CSC: missingness

- **benchmark_coverage**: resolved signals with an available primary benchmark / resolved signals >= 0.95
- **failure_label**: INCONCLUSIVE_MISSINGNESS (candidate does not advance)
- **outcome_categories**: RESOLVED; MISSED_ENTRY; UNRESOLVED_ENTRY_GAP; UNRESOLVED_EXIT_GAP; UNRESOLVED_EXIT_NO_BAR; EXCLUDED_BOUNDARY
- **outcome_coverage**: RESOLVED / (RESOLVED + UNRESOLVED_*) >= 0.95
- **sensitivity**: Delta with unresolved outcomes assigned -1R and +1R; unpaired difference of means; both reported for every hypothesis

### CSC: evidence_status

- **boundary_rule**: A signal is eligible only if its decision, entry, nominal exit and the 96-hour closure-delayed look-ahead all lie inside [2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC); benchmark candidates obey the same rule. No outcome, benchmark or cost-calibration read may cross into R0 (2026-06-05 onward) without an explicit named authorisation; the code raises R0AccessError. Cost calibration and any research acquisition are restricted to the authorised evidence windows.
- **excluded_known_contaminated**: 2026-09-05 to 2026-12-03, including the 14-signal sample and the sub-hourly pilot. Examined in earlier phases; excluded from Stages 1-3 for comparability with Phase 3 and never eligible as untouched evidence.
- **frozen_prospective**: Data with decision instants strictly after a candidate's own freeze instant, collected by the frozen candidate pipeline. The only evidence that counts toward qualification (decision D3): no historical-reserve and no sealed interim evidence counts.
- **historical_reserve_R0**: 2026-06-05 to 2026-09-04 (the Phase 1 embargo). Not read for any strategy outcome in Phases 0-3 and not read for any Phase 4 outcome in Stages 1-3. Disclosure: full-sample market-descriptive statistics (median ATR and spread-to-ATR arithmetic) computed during specification development included this window; no signal or return of any hypothesis was computed. Each nominated candidate receives exactly one pre-registered, non-gating look after nomination rules are applied; it cannot influence candidate selection or specification amendments (decision D3). Access is blocked in code (R0AccessError) without explicit authorisation.
- **interim_post_exposure**: Data after 2026-12-03 and before a candidate's freeze instant: not eligible for qualification (decision D3); it may be used only as clearly labelled exploratory evidence.
- **stage_1_3_sample_window**: 2021-12-05 to 2026-06-04 inclusive (the Phase 3 development plus validation span). All of it is research-exposed and is never described as an untouched holdout for any Phase 4 hypothesis.

### CSC: risk_limits

- **decision**: D5
- **measures_reported_in_historical_evaluation**: max drawdown (signal-ordered, exit-ordered, concurrent); tail loss: p95/p99 trade R, 5% expected shortfall, worst day; net exposure per currency and simultaneous-exposure maxima; pair and quarter concentration; leg correlation (RS-1)
- **sizing**: equal nominal 1R risk per trade for research comparison; no capital allocation or live trading is authorised
- **status**: Numerical qualification limits are fixed BEFORE candidate nomination and before any prospective freeze; never selected retrospectively.

### CSC: stage gates (normative text is in `ALPHA_ALTERNATIVE_RESEARCH_PROTOCOL.md`)

- **stage1** (Market-behaviour effectiveness): labels: ['PASS', 'PASS_FRAGILE', 'REJECT_NO_EFFECT', 'REJECT_REVERSE_EFFECT', 'REJECT_BELOW_COST', 'INCONCLUSIVE_UNDERPOWERED', 'INCONCLUSIVE_MISSINGNESS']; numeric: {'alpha': 0.05, 'benchmark_coverage_min': 0.95, 'ess_min': 100, 'n_signals_min': 150, 'outcome_coverage_min': 0.95}; pass_all_of: ['Delta > 0', 'Holm-adjusted p < 0.05', 'mean gross R >= mean modelled round-trip cost in R at the 5-day-sample p50 spread (break-even screen)', 'n_signals >= 150', 'ESS >= 100']; primary_comparisons_max: 8; reverse_effect_note: A significant reverse effect is recorded but never converted into a reversed strategy; that would be a new hypothesis needing its own pre-registration.; statistic: Delta = mean_i (gross_R_i - e_i) at the hypothesis' primary horizon, vs its named primary benchmark; test: two-sided null-centred paired block-bootstrap p-value (inference.test), Holm over the Stage 1 family at alpha = 0.05; horizon-dependent block length
- **stage2** (Cost-adjusted economic feasibility): bonferroni_over_survivors: True; pass_all_of: ['net PF at the primary cost >= 1.30', 'net mean R > 0 under the p95 spread stress', 'bootstrap probability that net mean R > 0 is at least 0.80 (screen; confirmation is prospective)']; population: Stage 1 survivors only
- **stage3** (Historical robustness and chronological assessment): concentration_definition: share_u = max(0, net R_u) / sum_v max(0, net R_v) over units v (pairs; quarters). Negative contributions never enter the denominator.; folds: five consecutive folds starting 2021-12-05: four 12-month folds ending 2022-12-04, 2023-12-04, 2024-12-04 and 2025-12-04, and a fifth fold of 2025-12-05 to 2026-06-04 (half length); a fold with fewer than 20 trades is uninformative; pass_all_of: ['at least 3 informative folds (>= 20 net trades each) and net mean R > 0 in at least ceil(0.8 m) of the m informative folds', 'leave-one-pair-out net PF >= 1.15 for every conclusive omission (omissions leaving < 150 trades are inconclusive; more than 2 of 7 inconclusive makes Stage 3 inconclusive)', 'every predefined one-at-a-time sensitivity point has net mean R > 0 and at least two thirds have net PF >= 1.30', 'total net R > 0 and |total net R| >= 5 percent of the sum of absolute unit contributions; positive-contribution share of any single pair <= 40 percent and of any calendar quarter <= 25 percent', 'lower bound of the 95 percent MBB interval of net mean R > 0 at the primary block length']; walk_forward_note: No parameter is fitted, so no re-estimation is possible or implied; chronological folds test stability of a fixed rule. Rolling trailing windows inside a rule are point-in-time by construction.
- **stage4** (Frozen prospective qualification (single pre-specified final evaluation)): ess_monitoring: ESS is computed monthly from variance and dependence only; the mean is not inspected for the stopping decision; the size of the procedure is validated by simulation.; final_evaluation: Exactly one final evaluation, at the first month-end checkpoint at which prospective ESS >= 500 (frozen variance-ratio estimator on net R). No repeated attempts after a failed final evaluation without a new approved protocol and a new freeze.; futility_look: one non-binding-for-success look at ESS = 250: stop for futility if the 80 percent one-sided upper confidence bound of net mean R is <= 0; no early success claim is permitted; max_concurrent_candidates: 2; maximum_duration: Not assumed here; to be set by management at Gate G from the measured Stage 1 frequency and dependence.; success: ['ESS >= 500 on prospective trades only', 'net PF >= 1.30 at observed prospective execution costs', 'robust positive expectancy as defined in retained_qualification_thresholds', 'management-approved risk, drawdown and concentration limits satisfied (decision D5)']

### CSC: Gate E amendments applied in this version

- **Amendment 1 - Bootstrap block length for overlapping multi-day returns.** Primary block L = max(5, ceil(1.4 x H)) calendar days for a horizon of H trading days (7 for H = 5, 14 for H = 10, 5 for intraday holds), fixed by this rule before any result. Sensitivity block lengths: 1, 2, 3, 5, 10, 20 and 2L, 3L. A result significant at the primary length whose raw p-value at 2L or 3L is not below 0.05 is labelled PASS_FRAGILE for management review at Gate G; it is not an automatic failure and not an automatic pass.
- **Amendment 2 - Primary statistical test: null-centred paired block bootstrap.** Test statistic Delta = mean of paired differences d_i = gross R_i - benchmark e_i. H0: E[d] = 0 is tested by centring d_i - dbar and resampling the centred series with the same circular day blocks over the pooled calendar-day axis (all pairs share the axis, so common market shocks stay inside a block); p = (1 + #{|T*c| >= |dbar|}) / (B + 1). Overlapping marginal confidence intervals are never used as a test. ESS = s_d^2 / Var_boot(mean d). Degenerate cases (n < 5, constant differences, zero bootstrap variance) return an explicit status and p = NaN. The Monte Carlo error of benchmark expectations is reported and flagged MC_NOISE_MATERIAL when its variance exceeds 5 percent of the bootstrap variance. Size and power are demonstrated by simulation in ALPHA_STATISTICAL_METHOD_VALIDATION.md.
- **Amendment 3 - Prospective qualification as one pre-specified final evaluation.** Stage 4 has a single final evaluation at the first month-end checkpoint at which the effective sample size of prospective net-R trades, estimated by the frozen variance-ratio estimator, is at least 500. The frozen decision rule is applied once. ESS is a second-moment (variance and dependence) quantity; the mean is never inspected for the stopping decision before that checkpoint; the size of this procedure is demonstrated by simulation. The futility look at ESS 250 is retained and cannot declare success. After a failed final evaluation no further attempt is made without a new management-approved protocol and a new freeze.
- **Amendment 4 - Daily-bar completeness against expected session evidence.** A NY trading day is classified per pair as COMPLETE (24/24 expected hourly slots), HOLIDAY_SHORTENED / HOLIDAY_CLOSED (every missing slot lies in a run of at least 6 consecutive slots that is absent in all seven pairs, on a label listed in the versioned holiday calendar) or INVALID_DATA_LOSS. A day with unexplained missing observations is never valid merely because it has 12 or more bars. Invalid days remain in the index as NaN rows; any lookback window that contains one yields no signal; nothing is imputed.
- **Amendment 5 - Closure-delayed exits and missed entries need affirmative closure evidence.** A missing entry bar is a missed_entry only if the target instant is inside the weekly closure (Friday 17:00 to Sunday 17:00 New York) or an explained holiday closure run; otherwise the outcome is UNRESOLVED_ENTRY_GAP. A closure-delayed exit requires the target instant inside such a closure and every expected hourly slot up to the first real traded open (within 96 hours) to be closure-explained; otherwise UNRESOLVED_EXIT_GAP; no later bar in 96 hours gives UNRESOLVED_EXIT_NO_BAR.
- **Amendment 6 - Risk definition and stop anchor.** R unit D = 2.0 x ATR14, a nominal price distance anchored at the entry mid price (and for intraday hypotheses the ATR14 of the most recent closed NY trading day). The executable entry-to-stop distance is D + s/2 (the half-spread already sits in the executable entry price), so spread is charged once, in the executable prices. Entry slippage and gap excess beyond the stop level are separate, named line items. 1R always means D.
- **Amendment 7 - Primary slippage and financing assumptions; modelled versus observed.** Primary slippage: 0.5 x spread adverse on every market fill (0 and 1.0 x are sensitivities). Primary financing: policy-rate differential plus a 1 percent per annum provider markup, applied adversely to both long and short positions, Wednesday roll counted as three days; 0 and 2 percent markups are sensitivities. Every cost input carries an evidence grade: OBSERVED_BID_ASK, MODELLED_SESSION_MEDIAN or MODELLED_SNAPSHOT; Stage 2 results are labelled PROVISIONAL unless the spread grade is OBSERVED_BID_ASK. The financing proxy is never presented as observed broker financing.
- **Amendment 8 - Unified outcome categories, coverage and missingness sensitivity.** Every accepted signal receives exactly one of RESOLVED, MISSED_ENTRY, UNRESOLVED_ENTRY_GAP, UNRESOLVED_EXIT_GAP, UNRESOLVED_EXIT_NO_BAR, EXCLUDED_BOUNDARY. Outcome coverage = RESOLVED / (RESOLVED + the three UNRESOLVED categories) must be at least 0.95; benchmark coverage (resolved signals with an available benchmark) must be at least 0.95; otherwise the Stage 1 label is INCONCLUSIVE_MISSINGNESS and the candidate does not advance. Missingness sensitivity: Delta with unresolved outcomes set to -1R and +1R, and the unpaired difference of means. Benchmark availability rules: E_timing pool >= 20; E_placebo_window >= half of the admissible windows; E_permutation stratum >= 5 signals; E_cross_section >= 3 of the other 6 pairs.
- **Amendment 9 - Sample boundaries and purging of complete trade horizons.** A signal is eligible only if its decision, entry, nominal exit and the 96-hour closure-delayed look-ahead all lie inside [2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC); benchmark candidates obey the same rule. No outcome, benchmark or cost-calibration read may cross into R0 (2026-06-05 onward) without an explicit named authorisation; the code raises R0AccessError. Cost calibration and any research acquisition are restricted to the authorised evidence windows.
- **Amendment 10 - London / New York daylight-saving mismatch weeks.** Calendar logic is tested on the weeks when London and New York are not 5 hours apart, on holidays, week boundaries and scheduled exits. SS-1 placebo admissibility is evaluated from actual instants (non-overlap, same NY day, no 16:00-18:00 NY intersection) and yields 9 admissible windows in normal and mismatch weeks. SS-2 trades in mismatch weeks exit at the open of the 16:00 New York bar (half-open hold interval, it ends where the rollover buffer begins); they are flagged dst_mismatch_week and reported with and without them as a pre-specified sensitivity.
- **Amendment 11 - Stage 3 folds, concentration denominators, negative and near-zero contributions.** Informative folds: m folds with >= 20 net trades, m >= 3 required; required positive folds = ceil(0.8 m). Concentration shares use positive contributions only: share_u = max(0, net R_u) / sum_v max(0, net R_v) over units v (pairs, quarters); total net R must be positive and |total net R| >= 5 percent of the sum of absolute unit contributions, else the concentration test FAILS. A leave-one-pair-out set with fewer than 150 remaining trades is inconclusive; Stage 3 is inconclusive if more than 2 of 7 omissions are inconclusive.
- **Amendment 12 - Literature references verified; family-level versus exact-specification evidence.** Each reference was checked against bibliographic and abstract records (not full texts). The evidence they provide is family-level (the behaviour class), not evidence for these exact specifications, which are untested; Gao et al. (2018) concerns equity indices only. See references_verification in each specification.
- **Amendment 13 - Prospective qualification feasibility.** Per hypothesis: structural maximum trading frequency under the pair-lock, a measured-frequency placeholder to be filled at Stage 1, a design-effect scenario table and illustrative qualification durations (see feasibility). The durations are lower bounds under assumed utilisation, not forecasts.

### CSC: clarifications of the Gate E text (flagged for management confirmation)

- **C-1 - Pair-lock is outcome-independent.** The lock set is the set of signals accepted by the lock, determined only by signals and nominal schedules; it does not depend on later outcomes (missed entry, stop, data gap), so Stage 1, Stage 2 and the benchmarks see identical populations.
- **C-2 - E_cross_section direction is USD-relative.** 'Same leg direction' means the same orientation against USD (long or short the non-USD currency), so a short-USDJPY leg is benchmarked by long-foreign-currency legs of the other pairs. The literal pair-sign reading (same long/short of the pair) gives the benchmark the opposite USD exposure for quote-USD pairs and is reported as a descriptive secondary only. Requires management confirmation at Gate F.
- **C-3 - Freshness needs a defined previous state.** S_{d-1} must be computable; the first computable day therefore cannot fire, and the effective warm-up is one day longer than the longest lookback.
- **C-4 - Scheduled exits count weekday dates.** The N-th trading day after the decision date counts Monday-Friday dates, skipping calendar days listed as closed all day; the schedule never depends on market-data validity. Exit clock 18:00 New York.
- **C-5 - Mismatch-week trades are retained and flagged.** Trades in London/New York daylight-saving mismatch weeks are retained and flagged, not dropped; see amendment 10.
- **C-6 - E_timing pool excludes the signal's own information window (found by validation).** Statistical-validation simulations on random-walk markets showed that the Gate E E_timing definition (random same-pair, same-half-year days) is biased for direction-conditioned rules: the pool contains the price changes that determined the signal's direction, so for TC-1 on a random walk the mean paired difference was about -0.11 R and the test rejected in 50 percent of replications at the nominal 5 percent. Candidate days whose forward window overlaps the direction-determining increments of the signal (calendar days from signal date minus ceil((direction_lookback + horizon) x 7/5) up to the signal date) are therefore excluded from the pool. direction_lookback = lookback_days (TC-1), trend_lookback_days (TC-2), move_lookback_days (MR-1), channel_days + 1 (VB-1), 1 (VB-2); magnitude-only gates are sign-symmetric and do not count. This is a methodological correction to the benchmark, not to any hypothesis; it requires management confirmation at Gate F.

### CSC: retained qualification thresholds

- **cost_adjusted_profit_factor_min**: 1.3
- **min_effective_out_of_sample_trades**: 500
- **net_expectancy**: robust positive: net mean R > 0 with the lower bound of the two-sided MBB confidence interval (level 1 - 0.05/k, k = number of candidates frozen concurrently) above zero, and net mean R > 0 under the p95 spread stress
- **note**: Thresholds are retained from ALPHA_FROZEN_RESEARCH_PROTOCOL.md and are never optimisation targets or relaxed for unsuccessful candidates.

## TC-1: Volatility-scaled 20-day time-series momentum

*Family:* trend_continuation  |  *Version:* 1.1.0  |  *Convention:* CSC 1.1.0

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

**Entry eligibility.** CSC entry rule: H1 bar opening at decision + 60 minutes within 60 s, else MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP; fresh-signal rule; pair-lock to the nominal exit.

**Executable price convention.** Long at ask (mid open + s/2), short at bid (mid open - s/2), modelled spread s per CSC costs.

**Holding period and exit.** Time exit at 18:00 New York on the 10th valid trading day after the entry day (CSC closure-delayed exit if closed). Catastrophic stop at 2.0 x ATR14 from Stage 2 onward; Stage 1 is stop-free. A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at the decision instant; equal 1R risk per trade. The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation).

**Expected transaction costs.** Indicative round-trip spread cost, one full modelled spread in R units: about 0.006-0.013 R at the 5-day-sample p50 spreads and 0.022-0.140 R at the static snapshot (market-descriptive arithmetic with no signal involved; see ALPHA_EXECUTION_COST_EVIDENCE_PLAN.md). Financing over a 10-trading-day hold is of the order of 0.0015-0.008 R per calendar day for 1-4 percent annual differentials, in the direction of the carry (arithmetic, not measured) and is material relative to spread. Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed.

**Primary performance metric.** Stage 1: mean gross signed R at the 10-trading-day horizon. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing: matched random-timing benchmark (same pair, same direction, same calendar half-year).

**Secondary (descriptive) benchmark.** Descriptive only: the unthresholded sign of the 20-day return, fresh transitions of that sign, same horizon.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 (pooled calendar-day axis; primary block length L = 14 calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, 14, 28, 42; 10,000 resamples; seed 20261206), on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Decision-opportunity ceiling: about 940 Monday-Thursday decision days per pair in the Stage 1-3 window 2021-12-05..2026-06-04 (7 pairs); the realised signal count is an outcome of the rule and has not been computed. The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the Stage 3 one-at-a-time sensitivity shows a negative net mean R at any predefined point.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `lookback_days` in [10, 20, 40]; `z_threshold` in [0.5, 1.0, 1.5]; `horizon_days` in [5, 10, 20]

**Prior exposure disclosure.** The programme previously examined canonical A3 (H4 trend-plus-pattern, 4-30 hour horizons) and a naive H1 MA20/50 trend benchmark and found no measurable edge over 2021-12-05..2026-06-04. That is research exposure to short-horizon trend-following behaviour in the same price history. This hypothesis uses daily bars and a multi-day horizon, a different measurement scale, but its outcomes are not independent of that history. All Stage 1-3 results will be labelled research-exposed. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. ): Moskowitz, Ooi and Pedersen (2012), Time series momentum, Journal of Financial Economics 104(2), 228-250; Menkhoff, Sarno, Schmeling and Schrimpf (2012), Currency momentum strategies, Journal of Financial Economics 106(3), 660-684; Neely, Weller and Ulrich (2009), The adaptive markets hypothesis: evidence from the foreign exchange market, Journal of Financial and Quantitative Analysis 44(2), 467-488

**Reference verification and evidence type.**

- Moskowitz, Ooi and Pedersen (2012), Time series momentum, Journal of Financial Economics 104(2), 228-250: verified from bibliographic record and abstract; evidence type: family-level (time-series momentum across 58 liquid instruments including currency forwards); caveat: Not a test of this exact daily 20-day z-score rule or of OANDA spot execution.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), Currency momentum strategies, Journal of Financial Economics 106(3), 660-684: verified from bibliographic record and abstract; evidence type: family-level (cross-sectional currency momentum, monthly portfolios); caveat: Horizons and portfolio construction differ from RS-1; profits reported concentrated in high-spread, high-idiosyncratic-volatility currencies.
- Neely, Weller and Ulrich (2009), The adaptive markets hypothesis: evidence from the foreign exchange market, Journal of Financial and Quantitative Analysis 44(2), 467-488: verified from bibliographic record and abstract; evidence type: family-level and cautionary (technical-rule profits in FX had disappeared by the early 1990s and reappear only episodically); caveat: A reason for a low prior, not support for any exact rule.

**Prospective qualification feasibility.** Structural maximum 176.4 trades per year (7 pairs x 252/10 (pair-lock to the 10-trading-day nominal exit)). An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound. Measured frequency: NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G). Dependence: NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.

| Design effect | Utilisation of structural max | Trades for ESS 500 | Illustrative years |
|---|---|---|---|
| 1.5 | 1.0 | 750 | 4.25 |
| 1.5 | 0.5 | 750 | 8.5 |
| 1.5 | 0.25 | 750 | 17.01 |
| 2.0 | 1.0 | 1000 | 5.67 |
| 2.0 | 0.5 | 1000 | 11.34 |
| 2.0 | 0.25 | 1000 | 22.68 |
| 3.0 | 1.0 | 1500 | 8.5 |
| 3.0 | 0.5 | 1500 | 17.01 |
| 3.0 | 0.25 | 1500 | 34.01 |

Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected.

## TC-2: Pullback continuation inside an established 60-day trend

*Family:* trend_continuation  |  *Version:* 1.1.0  |  *Convention:* CSC 1.1.0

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

**Entry eligibility.** CSC entry rule and pair-lock. A missing entry bar is MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP (CSC 1.1.0).

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC.

**Holding period and exit.** Time exit at 18:00 New York on the 5th valid trading day after entry. Stop 2.0 x ATR14 from Stage 2. A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at decision. The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation).

**Expected transaction costs.** Same spread arithmetic as TC-1 (about 0.006-0.013 R at p50; 0.022-0.140 R static). Financing over about five trading days; direction-dependent. Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed.

**Primary performance metric.** Stage 1: mean gross signed R at 5 trading days. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing (same pair, same direction, same half-year).

**Secondary (descriptive) benchmark.** Descriptive only: fresh entries of the 60-day trend state alone, without the pullback requirement.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 (pooled calendar-day axis; primary block length L = 7 calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, 7, 14, 21; 10,000 resamples; seed 20261206), on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 940 decision days per pair in the Stage 1-3 window after a 61-day warm-up; the joint trend-and-pullback event is expected to be rare, so INCONCLUSIVE_UNDERPOWERED is a real possibility and is an acceptable outcome. The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the pullback condition does not add value over the trend-state-only secondary benchmark at Stage 1 in point estimate (descriptive flag, reported to management, not a rejection by itself).

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `trend_lookback_days` in [40, 60, 90]; `pullback_depth_atr` in [0.5, 1.0, 1.5]; `horizon_days` in [5, 10]

**Prior exposure disclosure.** The programme previously examined canonical A3 (H4 trend-plus-pattern, 4-30 hour horizons) and a naive H1 MA20/50 trend benchmark and found no measurable edge over 2021-12-05..2026-06-04. That is research exposure to short-horizon trend-following behaviour in the same price history. This hypothesis uses daily bars and a multi-day horizon, a different measurement scale, but its outcomes are not independent of that history. All Stage 1-3 results will be labelled research-exposed. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. ): Moskowitz, Ooi and Pedersen (2012), Time series momentum, Journal of Financial Economics 104(2), 228-250; Park and Irwin (2007), What do we know about the profitability of technical analysis?, Journal of Economic Surveys 21(4), 786-826

**Reference verification and evidence type.**

- Moskowitz, Ooi and Pedersen (2012), Time series momentum, Journal of Financial Economics 104(2), 228-250: verified from bibliographic record and abstract; evidence type: family-level (time-series momentum across 58 liquid instruments including currency forwards); caveat: Not a test of this exact daily 20-day z-score rule or of OANDA spot execution.
- Park and Irwin (2007), What do we know about the profitability of technical analysis?, Journal of Economic Surveys 21(4), 786-826: verified from bibliographic record and abstract; evidence type: family-level survey (mixed evidence; data-snooping and cost caveats); caveat: A survey, not a test of these specifications.

**Prospective qualification feasibility.** Structural maximum 352.8 trades per year (7 pairs x 252/5). An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound. Measured frequency: NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G). Dependence: NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.

| Design effect | Utilisation of structural max | Trades for ESS 500 | Illustrative years |
|---|---|---|---|
| 1.5 | 1.0 | 750 | 2.13 |
| 1.5 | 0.5 | 750 | 4.25 |
| 1.5 | 0.25 | 750 | 8.5 |
| 2.0 | 1.0 | 1000 | 2.83 |
| 2.0 | 0.5 | 1000 | 5.67 |
| 2.0 | 0.25 | 1000 | 11.34 |
| 3.0 | 1.0 | 1500 | 4.25 |
| 3.0 | 0.5 | 1500 | 8.5 |
| 3.0 | 0.25 | 1500 | 17.01 |

Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected.

## MR-1: Three-day overshoot reversal in non-trending conditions

*Family:* mean_reversion  |  *Version:* 1.1.0  |  *Convention:* CSC 1.1.0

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

**Entry eligibility.** CSC entry rule and pair-lock. A missing entry bar is MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP (CSC 1.1.0).

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC.

**Holding period and exit.** Time exit at 18:00 New York on the 5th valid trading day after entry. Stop 2.0 x ATR14 from Stage 2. A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at decision. The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation).

**Expected transaction costs.** Same spread arithmetic as TC-1; a 5-day hold carries financing of the order of 0.0015-0.008 R per calendar day depending on the rate differential and direction (arithmetic, not measured). Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed.

**Primary performance metric.** Stage 1: mean gross signed R at 5 trading days. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing (same pair, same direction, same half-year).

**Secondary (descriptive) benchmark.** Descriptive only: the same contrarian rule without the regime filter.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 (pooled calendar-day axis; primary block length L = 7 calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, 7, 14, 21; 10,000 resamples; seed 20261206), on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 940 decision days per pair in the Stage 1-3 window; a 2-sigma three-day move inside a weak-trend regime is expected to be uncommon, so underpowered outcomes are plausible and acceptable. The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if Stage 3 shows concentration (more than 40 percent of net R in one pair), which would indicate a pair-specific artefact rather than a market behaviour.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `move_z_threshold` in [1.5, 2.0, 2.5]; `regime_z_max` in [0.5, 1.0, 1.5]; `horizon_days` in [5, 10]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. No literature is relied upon for this rule.): Evidence on short-horizon FX reversal is mixed; no specific citation is relied upon.

**Reference verification and evidence type.**

- Evidence on short-horizon FX reversal is mixed; no specific citation is relied upon.: verified from n/a; evidence type: none relied upon; caveat: No literature is cited as support.

**Prospective qualification feasibility.** Structural maximum 352.8 trades per year (7 pairs x 252/5). An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound. Measured frequency: NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G). Dependence: NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.

| Design effect | Utilisation of structural max | Trades for ESS 500 | Illustrative years |
|---|---|---|---|
| 1.5 | 1.0 | 750 | 2.13 |
| 1.5 | 0.5 | 750 | 4.25 |
| 1.5 | 0.25 | 750 | 8.5 |
| 2.0 | 1.0 | 1000 | 2.83 |
| 2.0 | 0.5 | 1000 | 5.67 |
| 2.0 | 0.25 | 1000 | 11.34 |
| 3.0 | 1.0 | 1500 | 4.25 |
| 3.0 | 0.5 | 1500 | 8.5 |
| 3.0 | 0.25 | 1500 | 17.01 |

Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected.

## VB-1: Compression-to-breakout (20-day channel after range contraction)

*Family:* volatility_compression_breakout  |  *Version:* 1.1.0  |  *Convention:* CSC 1.1.0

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

**Entry eligibility.** CSC entry rule and pair-lock. A missing entry bar is MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP (CSC 1.1.0).

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC. Breakout days may have wider spreads; the p95 stress is the relevant sensitivity.

**Holding period and exit.** Time exit at 18:00 New York on the 10th valid trading day after entry. Stop 2.0 x ATR14 from Stage 2. A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at decision. The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation).

**Expected transaction costs.** Same spread arithmetic as TC-1; financing over a 10-trading-day hold is material relative to spread (direction-dependent). Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed.

**Primary performance metric.** Stage 1: mean gross signed R at 10 trading days. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing (same pair, same direction, same half-year).

**Secondary (descriptive) benchmark.** Descriptive only: 20-day channel breakouts without the compression condition.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 (pooled calendar-day axis; primary block length L = 14 calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, 14, 28, 42; 10,000 resamples; seed 20261206), on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 940 decision days per pair in the Stage 1-3 window after a 181-day warm-up; compression followed by a breakout is expected to be uncommon, so underpowered outcomes are plausible and acceptable. The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if Stage 3 shows the effect confined to one calendar year (no informative fold other than one positive).

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `channel_days` in [10, 20, 40]; `compression_percentile` in [0.1, 0.2, 0.3]; `horizon_days` in [5, 10, 20]

**Prior exposure disclosure.** The programme previously examined canonical A3 (H4 trend-plus-pattern, 4-30 hour horizons) and a naive H1 MA20/50 trend benchmark and found no measurable edge over 2021-12-05..2026-06-04. That is research exposure to short-horizon trend-following behaviour in the same price history. This hypothesis uses daily bars and a multi-day horizon, a different measurement scale, but its outcomes are not independent of that history. All Stage 1-3 results will be labelled research-exposed. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. ): Park and Irwin (2007), What do we know about the profitability of technical analysis?, Journal of Economic Surveys 21(4), 786-826; Neely, Weller and Ulrich (2009), The adaptive markets hypothesis: evidence from the foreign exchange market, Journal of Financial and Quantitative Analysis 44(2), 467-488

**Reference verification and evidence type.**

- Park and Irwin (2007), What do we know about the profitability of technical analysis?, Journal of Economic Surveys 21(4), 786-826: verified from bibliographic record and abstract; evidence type: family-level survey (mixed evidence; data-snooping and cost caveats); caveat: A survey, not a test of these specifications.
- Neely, Weller and Ulrich (2009), The adaptive markets hypothesis: evidence from the foreign exchange market, Journal of Financial and Quantitative Analysis 44(2), 467-488: verified from bibliographic record and abstract; evidence type: family-level and cautionary (technical-rule profits in FX had disappeared by the early 1990s and reappear only episodically); caveat: A reason for a low prior, not support for any exact rule.

**Prospective qualification feasibility.** Structural maximum 176.4 trades per year (7 pairs x 252/10 (pair-lock, 10-day exit)). An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound. Measured frequency: NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G). Dependence: NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.

| Design effect | Utilisation of structural max | Trades for ESS 500 | Illustrative years |
|---|---|---|---|
| 1.5 | 1.0 | 750 | 4.25 |
| 1.5 | 0.5 | 750 | 8.5 |
| 1.5 | 0.25 | 750 | 17.01 |
| 2.0 | 1.0 | 1000 | 5.67 |
| 2.0 | 0.5 | 1000 | 11.34 |
| 2.0 | 0.25 | 1000 | 22.68 |
| 3.0 | 1.0 | 1500 | 8.5 |
| 3.0 | 0.5 | 1500 | 17.01 |
| 3.0 | 0.25 | 1500 | 34.01 |

Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected.

## VB-2: Range-expansion thrust closing at the day's extreme

*Family:* volatility_compression_breakout  |  *Version:* 1.1.0  |  *Convention:* CSC 1.1.0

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

**Entry eligibility.** CSC entry rule and pair-lock. A missing entry bar is MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP (CSC 1.1.0).

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC; high-volatility days may carry wider spreads and are an explicit stress target in the WP23 acquisition plan.

**Holding period and exit.** Time exit at 18:00 New York on the 5th valid trading day after entry. Stop 2.0 x ATR14 from Stage 2. A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 at decision (the ATR14 includes the expansion day itself). The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation).

**Expected transaction costs.** Same spread arithmetic as TC-1; stressed spreads on high-volatility days are the main uncertainty. Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed.

**Primary performance metric.** Stage 1: mean gross signed R at 5 trading days. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_timing (same pair, same direction, same half-year).

**Secondary (descriptive) benchmark.** Descriptive only: sign of the day's close-to-close return on expansion days without the close-location condition.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 (pooled calendar-day axis; primary block length L = 7 calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, 7, 14, 21; 10,000 resamples; seed 20261206), on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 940 decision days per pair in the Stage 1-3 window; expansion days with extreme closes are expected to be uncommon. The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the effect is confined to a single pair at Stage 3.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `expansion_multiple` in [1.25, 1.5, 2.0]; `clv_extreme` in [0.7, 0.8, 0.9]; `horizon_days` in [5, 10]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. No literature is relied upon for this rule.): No specific citation is relied upon; the rule is a standard range-expansion definition.

**Reference verification and evidence type.**

- No specific citation is relied upon; the rule is a standard range-expansion definition.: verified from n/a; evidence type: none relied upon; caveat: No literature is cited as support.

**Prospective qualification feasibility.** Structural maximum 352.8 trades per year (7 pairs x 252/5). An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound. Measured frequency: NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G). Dependence: NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.

| Design effect | Utilisation of structural max | Trades for ESS 500 | Illustrative years |
|---|---|---|---|
| 1.5 | 1.0 | 750 | 2.13 |
| 1.5 | 0.5 | 750 | 4.25 |
| 1.5 | 0.25 | 750 | 8.5 |
| 2.0 | 1.0 | 1000 | 2.83 |
| 2.0 | 0.5 | 1000 | 5.67 |
| 2.0 | 0.25 | 1000 | 11.34 |
| 3.0 | 1.0 | 1500 | 4.25 |
| 3.0 | 0.5 | 1500 | 8.5 |
| 3.0 | 0.25 | 1500 | 17.01 |

Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected.

## RS-1: Weekly cross-sectional currency momentum on USD legs

*Family:* relative_currency_strength  |  *Version:* 1.1.0  |  *Convention:* CSC 1.1.0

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

**Entry eligibility.** CSC entry rule at Monday 18:00 New York; a leg re-selected in consecutive weeks is closed and re-opened (no netting; costs charged twice); pair-lock to nominal exit applies. A missing entry bar is MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP (CSC 1.1.0).

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC.

**Holding period and exit.** Time exit at 18:00 New York on the 5th valid trading day after entry (the following Monday). Stop 2.0 x ATR14 per leg from Stage 2. A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 per leg at the decision instant; legs are separate trades with equal risk. Leg correlation is reported through the concentration measures. The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation).

**Expected transaction costs.** Same per-leg spread arithmetic as TC-1; two legs per week double the per-week cost; financing over five trading days is direction-dependent. Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed.

**Primary performance metric.** Stage 1: mean gross signed R per leg at 5 trading days. Stage 2: net profit factor and net mean R per leg.

**Primary comparison benchmark.** E_cross_section: same decision date, K = 100 draws of one of the other six USD pairs with the same USD-relative orientation as the leg (clarification C-2, requires management confirmation); the literal pair-sign reading is descriptive only.

**Secondary (descriptive) benchmark.** Descriptive only: each USD pair traded weekly in the direction of the sign of its own 20-day return, with no ranking.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 (pooled calendar-day axis; primary block length L = 7 calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, 7, 14, 21; 10,000 resamples; seed 20261206), on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: about 235 Monday decisions times at most 2 legs, i.e. at most about 470 legs in the Stage 1-3 window; effective sample size will be materially smaller because legs on a date share the USD factor. The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if more than 50 percent of the gross effect is explained by a single currency at Stage 3.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `lookback_days` in [10, 20, 40]; `legs_per_side` in [1, 2]; `horizon_days` in [5, 10]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. ): Menkhoff, Sarno, Schmeling and Schrimpf (2012), Currency momentum strategies, Journal of Financial Economics 106(3), 660-684; Asness, Moskowitz and Pedersen (2013), Value and momentum everywhere, Journal of Finance 68(3), 929-985

**Reference verification and evidence type.**

- Menkhoff, Sarno, Schmeling and Schrimpf (2012), Currency momentum strategies, Journal of Financial Economics 106(3), 660-684: verified from bibliographic record and abstract; evidence type: family-level (cross-sectional currency momentum, monthly portfolios); caveat: Horizons and portfolio construction differ from RS-1; profits reported concentrated in high-spread, high-idiosyncratic-volatility currencies.
- Asness, Moskowitz and Pedersen (2013), Value and momentum everywhere, Journal of Finance 68(3), 929-985: verified from bibliographic record and abstract; evidence type: family-level (cross-asset momentum factor including currencies); caveat: Monthly factors; not a weekly one-leg USD-relative strength rule.

**Prospective qualification feasibility.** Structural maximum 104.0 trades per year (52 Mondays x 2 legs). An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound. Measured frequency: NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G). Dependence: NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.

| Design effect | Utilisation of structural max | Trades for ESS 500 | Illustrative years |
|---|---|---|---|
| 1.5 | 1.0 | 750 | 7.21 |
| 1.5 | 0.5 | 750 | 14.42 |
| 1.5 | 0.25 | 750 | 28.85 |
| 2.0 | 1.0 | 1000 | 9.62 |
| 2.0 | 0.5 | 1000 | 19.23 |
| 2.0 | 0.25 | 1000 | 38.46 |
| 3.0 | 1.0 | 1500 | 14.42 |
| 3.0 | 0.5 | 1500 | 28.85 |
| 3.0 | 0.25 | 1500 | 57.69 |

Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected.

## SS-1: European-hours depreciation of EUR, GBP and CHF against USD

*Family:* session_behaviour  |  *Version:* 1.1.0  |  *Convention:* CSC 1.1.0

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

**Entry eligibility.** Scheduled entry bar must exist (open within 60 s of 08:00 London) else MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP; no added 60-minute buffer because the schedule is known in advance; one trade per pair per day.

**Executable price convention.** Short at bid, long at ask at the scheduled open, modelled spread per CSC. Opening-hour spread is the key cost uncertainty.

**Holding period and exit.** Time exit at the open of the H1 bar starting 13:00 London time (5 hours). Stop 2.0 x ATR14 from Stage 2 (not expected to be reached intraday). A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved. London/New York daylight-saving mismatch weeks: trades are flagged and reported with and without them.

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 of the most recent closed NY trading day; the expected move in a 5-hour window is a small fraction of 1R. The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation).

**Expected transaction costs.** One full modelled spread per round trip, about 0.006-0.013 R at p50 spreads (0.022-0.140 R static); negligible financing (intraday, no roll). Because the expected gross effect is small in R, cost dominance is the principal risk. Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed.

**Primary performance metric.** Stage 1: mean gross signed R of the 5-hour window. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_placebo_window: mean signed R of the 9 admissible same-length windows of the same pair and direction in the same NY trading day (start hours 23:00, 00:00, 01:00, 02:00, 03:00, 13:00, 14:00, 15:00, 16:00 London). The set is evaluated from actual instants and has 9 admissible windows in normal and mismatch weeks.

**Secondary (descriptive) benchmark.** Descriptive only: the same windows with the opposite direction.

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 (pooled calendar-day axis; primary block length L = 5 calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, 5, 10, 15; 10,000 resamples; seed 20261206), on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: 3 pairs x about 1,170 trading days = about 3,500 windows; the effective sample size is far smaller because the three pairs and adjacent days are dependent. The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the Stage 1 effect depends on a single pair, or if it does not exceed the mean modelled round-trip cost (REJECT_BELOW_COST).

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `window_start_london` in ['07:00', '08:00', '09:00']; `hold_hours` in [3, 5, 7]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. ): Breedon and Ranaldo (2013), Intraday patterns in FX returns and order flow, Journal of Money, Credit and Banking 45(5), 953-965; Andersen and Bollerslev (1997), Intraday periodicity and volatility persistence in financial markets, Journal of Empirical Finance 4(2-3), 115-158

**Reference verification and evidence type.**

- Breedon and Ranaldo (2013), Intraday patterns in FX returns and order flow, Journal of Money, Credit and Banking 45(5), 953-965: verified from bibliographic record and abstract; evidence type: family-level (intraday currency-return patterns related to home-market trading hours); caveat: Sample period, quotes and trading hours differ; not a test of the exact 08:00-13:00 London windows.
- Andersen and Bollerslev (1997), Intraday periodicity and volatility persistence in financial markets, Journal of Empirical Finance 4(2-3), 115-158: verified from bibliographic record and abstract; evidence type: family-level (intraday volatility periodicity, not return direction); caveat: Concerns volatility seasonality, not a directional return effect.

**Prospective qualification feasibility.** Structural maximum 756.0 trades per year (3 pairs x 252 trading days). An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound. Measured frequency: NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G). Dependence: NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.

| Design effect | Utilisation of structural max | Trades for ESS 500 | Illustrative years |
|---|---|---|---|
| 1.5 | 1.0 | 750 | 0.99 |
| 1.5 | 0.5 | 750 | 1.98 |
| 1.5 | 0.25 | 750 | 3.97 |
| 2.0 | 1.0 | 1000 | 1.32 |
| 2.0 | 0.5 | 1000 | 2.65 |
| 2.0 | 0.25 | 1000 | 5.29 |
| 3.0 | 1.0 | 1500 | 1.98 |
| 3.0 | 0.5 | 1500 | 3.97 |
| 3.0 | 0.25 | 1500 | 7.94 |

Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected.

## SS-2: European-morning direction continues into New York hours

*Family:* session_behaviour  |  *Version:* 1.1.0  |  *Convention:* CSC 1.1.0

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

**Entry eligibility.** CSC entry rule: H1 bar opening at 14:00 London (decision + 60 minutes) within 60 s, else MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP.

**Executable price convention.** Long at ask, short at bid, modelled spread per CSC; US-morning spread widening around scheduled releases is a stress target.

**Holding period and exit.** Time exit at the open of the H1 bar starting 20:00 London time (6 hours, 15:00 New York, before the rollover buffer). Stop 2.0 x ATR14 from Stage 2. A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved. London/New York daylight-saving mismatch weeks: trades are flagged and reported with and without them (the SS-2 exit then falls at the open of the 16:00 New York bar).

**Position-risk normalisation.** 1R = D = 2.0 x ATR14 of the most recent closed NY trading day. The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation).

**Expected transaction costs.** One full modelled spread per round trip, about 0.006-0.013 R at p50 (0.022-0.140 R static); no financing (closed before the roll). Cost dominance is the principal risk. Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed.

**Primary performance metric.** Stage 1: mean gross signed R of the 6-hour window. Stage 2: net profit factor and net mean R.

**Primary comparison benchmark.** E_permutation: direction permuted within pair x half-year strata, K = 200 permutations.

**Secondary (descriptive) benchmark.** Descriptive only: the same rule with no threshold (always trade the sign of m).

**Statistical testing and uncertainty.** Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 (pooled calendar-day axis; primary block length L = 5 calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, 5, 10, 15; 10,000 resamples; seed 20261206), on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.

**Minimum sample requirements.** Stage 1 requires at least 150 fired and entered signals and an effective sample size of at least 100; otherwise the outcome is INCONCLUSIVE_UNDERPOWERED, which does not advance and is never rescued by loosening the rule. Stage 3 folds with fewer than 20 trades are uninformative. Stage 4 requires an effective sample size of at least 500 prospective trades, whose calendar duration is not assumed. Ceiling: 7 pairs x about 1,170 days = about 8,200 decision opportunities; the threshold is expected to retain a minority; effective sample size is limited by cross-pair dependence. The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.

**Explicit rejection criteria.** Reject at Stage 1 on any CSC stage1 failure (labels REJECT_NO_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED), and record REJECT_REVERSE_EFFECT if Delta < 0 with a Holm-adjusted p below 0.05 (never converted into a reversed strategy). Reject at Stage 2 or Stage 3 on any CSC criterion. Also reject if the effect is confined to the days of scheduled US releases (a calendar artefact), assessed descriptively at Stage 3 only if a calendar source is approved.

**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** `threshold_atr` in [0.3, 0.5, 0.8]; `hold_hours` in [4, 6, 7]

**Prior exposure disclosure.** A3 results (including A3 session-slot breakdowns) were examined, but no signal of this hypothesis was ever computed. The seven-pair H1 history has been read by the programme for A3 and benchmark purposes, so all Stage 1-3 results are research-exposed and cannot qualify a candidate. No outcome of this hypothesis has been computed, inspected or estimated in specification development; parameter values are conventional units stated with their rationale, not tuned to any data.

**References** (Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. ): Gao, Han, Li and Zhou (2018), Market intraday momentum, Journal of Financial Economics 129(2), 394-414; Breedon and Ranaldo (2013), Intraday patterns in FX returns and order flow, Journal of Money, Credit and Banking 45(5), 953-965

**Reference verification and evidence type.**

- Gao, Han, Li and Zhou (2018), Market intraday momentum, Journal of Financial Economics 129(2), 394-414: verified from bibliographic record and abstract; evidence type: mechanism only; EQUITY-INDEX evidence (S&P 500 ETF), not FX; caveat: No evidence for currencies is claimed.
- Breedon and Ranaldo (2013), Intraday patterns in FX returns and order flow, Journal of Money, Credit and Banking 45(5), 953-965: verified from bibliographic record and abstract; evidence type: family-level (intraday currency-return patterns related to home-market trading hours); caveat: Sample period, quotes and trading hours differ; not a test of the exact 08:00-13:00 London windows.

**Prospective qualification feasibility.** Structural maximum 1764.0 trades per year (7 pairs x 252 trading days). An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound. Measured frequency: NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G). Dependence: NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.

| Design effect | Utilisation of structural max | Trades for ESS 500 | Illustrative years |
|---|---|---|---|
| 1.5 | 1.0 | 750 | 0.43 |
| 1.5 | 0.5 | 750 | 0.85 |
| 1.5 | 0.25 | 750 | 1.7 |
| 2.0 | 1.0 | 1000 | 0.57 |
| 2.0 | 0.5 | 1000 | 1.13 |
| 2.0 | 0.25 | 1000 | 2.27 |
| 3.0 | 1.0 | 1500 | 0.85 |
| 3.0 | 0.5 | 1500 | 1.7 |
| 3.0 | 0.25 | 1500 | 3.4 |

Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected.

