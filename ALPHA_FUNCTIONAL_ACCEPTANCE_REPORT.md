# Project Alpha — Phase 3 (Gate D): Functional Acceptance Report

Supersedes the Phase 2 version for this phase's work packages (the Phase 2 text is preserved in git history, commit `ac30181`). Every "Met" below cites an executed command or a committed artefact.
**Stopping at Gate D.** No candidate selected, no prospective evidence accessed, nothing frozen for a holdout.

## Qualification thresholds (retained, never optimisation targets)

| Criterion | Status | Evidence |
|---|---|---|
| Cost-adjusted profit factor ≥ 1.30 | **NOT MET** | Observed-p50 cost: development PF 0.999, validation 0.83; static-spread: below 1 in both periods. Gross: 1.08 / 0.90. |
| Positive robust expectancy | **NOT MET** | Gross +0.0195 R (dev) / −0.0239 R (val); net −0.0002 R / −0.0435 R; every bootstrap interval spans zero. |
| ≥ 500 effective out-of-sample trades | **NOT MET** | Validation ESS ≈ 305 (300–379 across block lengths 1–20 d); ≈ 895 trades (≈ 29 more months) would be needed; no prospective trades exist. |

**The preliminary conclusion stands: no demonstrated sustainable economic edge for canonical A3**, with the caveat that intervals are wide enough to leave a small effect (≈ ≤ 0.07 R) unexcluded.

## Work-package acceptance

| WP / item | Criterion | Status | Evidence |
|---|---|---|---|
| WP15 | Corrected canonical economic baseline, development/validation separated, purged | **Met** | `ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT.md`; `run_controls_v3.py`; 1,897 signals in exactly one category |
| WP15 | Population reconciliation (523 → 521 → 520; 38 → missed_entry; 3,792 → 1,897) | **Met** | `ALPHA_POPULATION_RECONCILIATION.md` |
| WP15 | ESS distinct from cluster count; variance-ratio ESS | **Met** | `block_bootstrap.mbb_mean_summary`; `ALPHA_STATISTICAL_UNCERTAINTY_REPORT.md` |
| WP15 | Serial dependence preserved; block-length sensitivity (1/2/3/5/10/20 d) | **Met** | moving-block bootstrap over calendar days; tables in the uncertainty report |
| WP15 | Entry sensitivity in pair-specific pips, ATR and R, with economic impact | **Met** | `output_gate_d/entry_sensitivity_v2*.{json,csv}`; baseline report |
| WP15 | Signal-ordered vs exit-ordered vs concurrent drawdown with exit timestamps | **Met** | `drawdown.py` (+ tests); dev 16.22 / 15.23 / 16.10 R, val 37.89 / 37.89 / 38.71 R |
| WP15 | `bar_close + 4h` entry convention demonstrated against canonical signals | **Met** | 14/14 real signals; 4 h-delay test; all 1,897 close−open = 4 h; first H1 open = `bar_close_utc` on 1,680 eligible signals |
| WP15 | Weekend-closure outcomes reconciled to frozen policy; no manufactured prices | **Met** | 379 closure-delayed exits; 41 missed entries; 13 indeterminate retained and reported |
| WP15 | Entry-substitution sensitivity (H4 close vs executable H1 open, one-hour delay) | **Met** | S0 ΔR ≈ +0.002; S60 ΔR ≈ +0.004 dev / +0.0015 val, CI includes 0 |
| Freeze | Comparison definitions frozen before results | **Met** | commit `6ed09e3` precedes WP16–18 results (`b559564`); both frozen files unchanged since (`git diff` empty) |
| WP16 | Signal return distributions at 4/8/12/24/30 h, independent of stop/target; accuracy; magnitude asymmetry; benchmarks; costs | **Met** | `ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv`, `ALPHA_SIGNAL_EFFECTIVENESS_REPORT.md`; shared measurement cross-checked against V3 (7,318 returns, 0 mismatches) |
| WP17 | Conditional effectiveness over predefined, signal-time categories; multiple-testing-adjusted; exploratory labelling | **Met** | `ALPHA_CONDITIONAL_EFFECTIVENESS_RESULTS.csv`; Holm over 33 levels; 0 survivors; validation not examined |
| WP18 | Indicator attribution, development evidence only, no weight optimisation | **Met** | `ALPHA_INDICATOR_ATTRIBUTION_REPORT.md`, `ALPHA_INDICATOR_COMPARISON_RESULTS.csv`; 10 predefined variants; 0 credible candidates |
| WP19 | Research opportunity register (options A–E), A3 edge not assumed | **Met** | `ALPHA_RESEARCH_OPPORTUNITY_REGISTER.md` |
| Phase 2 carry-over | WP14 breakdown items left unmet in Phase 2 (drawdown, holding duration, effective sample) | **Now met for the economic population** | drawdown (three definitions), holding-hours, ESS; pair/session/period breakdowns for A3 are in WP16/WP17 outputs |
| Tests | Regression and unit tests | **Met** | `.venv/bin/python -m pytest alpha_phase0a/tests -q` → **110 passed** |
| Reproducibility | Source, dependencies, commands, seeds | **Met** | `alpha_phase0a/requirements.txt`, `alpha_phase0a/REPRODUCE.md`; seeds 20261204 / 20261205 |
| Safeguards | Production isolation; no V2/V3 changes; no orders; no paid data | **Met** | see closing section |

## Unmet, partially met or limited — stated explicitly

1. **All three qualification thresholds are unmet** (table above). This is a finding, not a defect.
2. **No prospective evidence exists.** All results are historical development/validation; the prospective holdout has not begun, and per protocol it cannot begin until a candidate and its complete decision rules are frozen. No such candidate exists.
3. **Entry price is a flagged substitution** (H4 close; 14 real signals differ from the substitute by median 0.003 R, p95 0.12 R, max 0.17 R). Sensitivity shows ≈ 0.002 R effect, but the true fill is unobserved.
4. **Costs rest on a 5-day observed-spread sample** (p50 primary, other percentiles and the static snapshot as sensitivities); no historical bid/ask is available (mid prices only).
5. **24 h / 30 h horizons exclude Friday and late-Thursday entries** (no fresh price at the deadline under the 120 s rule): the 30 h results describe Monday–Thursday entries. 4 h / 8 h rows cover the full eligible population.
6. **41 missed entries (2.4% / 2.3%) and 13 indeterminate trades** are excluded from performance; the trade-count and miss-rate effects are reported, not imputed. 379 exits (≈ 23% of determined trades) use the closure-delayed rule, which changes mean R by −0.015 relative to the retracted stale-close rule.
7. **The block-length choice (5 days) was frozen before WP16–18** but for the economic baseline it was designated after the sensitivity table was seen (disclosed); conclusions are unchanged across 1–20 days.
8. **Percentile-bootstrap intervals only**; cross-pair dependence is modelled only through shared calendar-day blocks; WP17 had limited power (levels' median ESS 148).
9. **No equivalence testing** (no margin was frozen); "not distinguishable" is the strongest claim made.
10. **Control A is still a 300-signal sample** (Phase 2 limitation, carried forward; full-population legacy reproduction remains out of scope).
11. **Phase 2 benchmark results are superseded** (look-ahead in benchmark D); the WP16 recomputation replaces them. The Phase 2 benchmark file is retained unmodified as evidence, not as a result.
12. **ORB inertness** (0 on every H4 bar) is a structural finding about the canonical construction; repairs are a new-strategy question (register, option A) and cannot be backtested intraday with only a 30-day M15 pilot.
13. **Raw Parquet data is not re-bundled in the zip** beyond what is committed in the repository (see the manifest); the zip contains code, tests, outputs, reports and evidence.

## Errors found and corrected during Phase 3 (documented, not hidden)

`query_range` month-boundary partition skip (fixed; regression test); stale-close time exits violating the freshness rule (V3); 38 `unresolved_closure` → `missed_entry`; benchmark D look-ahead (withdrawn "no bugs" claim);
mislabelled "effective sample size" (cluster counts); the "bar_close + 4h" wording; E-random accuracy mislabel in a draft WP16 file; an unverified draft number table in a draft baseline report (replaced by computed values before delivery).

## No production, strategy, V2, or V3 changes; no order placement; no paid data; no persistent service activation

All Phase 3 work used local stored data and local code under `alpha_phase0a/`. The production droplet (`159.65.19.136`) and its services were not accessed. `performance_scorer.py`, `src/combiner.py` and `src/spreads.py`
were imported read-only and are unmodified. No OANDA request was made in Phase 3 (all analysis ran on stored Parquet). No order was placed, no paid data purchased, no service started or reconfigured.
