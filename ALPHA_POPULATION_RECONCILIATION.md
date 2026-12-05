# Project Alpha — Phase 3 (Gate D): Population Reconciliation (final)

This document **supersedes** the WP15 checkpoint version (recoverable from commit `ee456c7`). Where the checkpoint text said otherwise, the statements
below are the corrected ones. Source of truth for every number: `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv` (1,897 rows, produced by `alpha_phase0a/run_controls_v3.py`);
the checkpoint CSV `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv` is preserved unmodified as evidence.

## Corrections to the checkpoint text

| Checkpoint statement | Status | Correct statement |
|---|---|---|
| "521 trades, 262 target, 259 stop" | **Incorrect as a description of the CSV** | The checkpoint CSV held 520 barrier-determined trades (262 target / 258 stop). 521 was the population before the boundary-straddle purge. |
| "38 unresolved_closure" | **Reclassified** | Under the frozen entry-eligibility rule none could have been entered: `missed_entry`. |
| "498 / 244 effective sample size" | **Incorrect label** | Cluster counts, not effective sample sizes (see `ALPHA_STATISTICAL_UNCERTAINTY_REPORT.md`). |
| "Time exits use the last available close" | **Violated the frozen 120 s freshness rule** | 379 closure-affected exits now use the first real open after the deadline (closure-delayed). |
| "Benchmark review found no bugs" | **Withdrawn** | Phase 2 benchmark D had a one-hour look-ahead in its reference price; recomputed in WP16. |

## 523 → 521 → 520 (management point 1)

| Step | Barrier-determined | Target | Stop |
|---|---|---|---|
| Phase 2 report filter `first_barrier ∈ {stop, target}` | 523 | 263 | 260 |
| − 2 `indeterminate_earlier_evidence_gap` rows (EURUSD 2022-05-11 17:00 target; USDCHF 2022-05-04 17:00 stop) | **521** | 262 | 259 |
| − 1 row purged at the development/validation boundary (EURUSD 2024-12-04 10:00 stop; its 30 h window straddles 2024-12-05) | **520** | 262 | 258 |
| V3, frozen entry and freshness rules applied | **520** | 262 | 258 |

The "previous corrected population" is 521 (pre-purge); the final economic population is 520 (post-purge). The one additional downgrade is the frozen boundary purge.
Development 369 + validation 151 = 520 (189/180 and 73/78 target/stop).

## All 1,897 signals — mutually exclusive categories (V3)

| Category | Count | Development | Validation |
|---|---|---|---|
| target | 262 | 189 | 73 |
| stop | 258 | 180 | 78 |
| time_exit — 30 h deadline, fresh price | 768 | 503 | 265 |
| time_exit — closure-delayed (first real open after deadline) | 379 | 250 | 129 |
| missed_entry (no real H1 open within 60 s) | 41 | 28 | 13 |
| indeterminate_evidence_gap (unexplained earlier gap) | 13 | 4 | 9 |
| purged_boundary_straddle | 1 | — | — |
| excluded_beyond_validation (embargo and known-contaminated windows) | 175 | — | — |
| **Total** | **1,897** | 1,154 | 567 |

Determined trades: development 1,122 (= 1,154 − 28 − 4), validation 545 (= 567 − 13 − 9).

### Checkpoint → V3 movements (net effect: 1,897 unchanged)

| Movement | Rows |
|---|---|
| `unresolved_closure` → `missed_entry` | 38 |
| `indeterminate_evidence_gap` → `missed_entry` | 3 |
| `indeterminate_evidence_gap` → `time_exit` (EURUSD 2025-07-30 21:00, USDCHF 2022-08-30 21:00; checkpoint windows were truncated by the `query_range` month-boundary bug, fixed with regression test) | 2 |
| Stale-close `time_exit` → closure-delayed `time_exit` (category unchanged, price changed) | 379 |

Checks: time_exit 1,145 + 2 = 1,147 (= 768 + 379); indeterminate 18 − 3 − 2 = 13; unresolved_closure 38 − 38 = 0; missed_entry 0 + 38 + 3 = 41. All balance.

## 3,792 → 1,897 (unchanged from Phase 2)

The original 3,792 counted every `no_trade` direction transition as a signal; only non-`no_trade` signals are scored (matching `performance_scorer.py`).
1,897 is the fired-signal count; 14/14 parity with the real logged signals is unaffected.

## Weekend-closure outcomes versus the frozen closure policy (management point 7)

* **Entry side.** A signal whose decision instant falls in the closure has no real H1 open within 60 s and cannot be entered: 41 `missed_entry`
  (28 development, 13 validation = 2.4% and 2.3% of in-period signals). They are excluded from performance and reported as a miss rate; no entry price was manufactured.
* **Exit side.** When the 30 h deadline falls in a closure the trade exits at the **first real traded H1 open after the deadline** (379 trades; median delay 30 h, p95 46 h, i.e. the Sunday reopen). If no later observation existed the trade stays unresolved. No exit price was interpolated or carried forward.
* **Effect.** Mean R of these 379 is −0.0094 under the policy versus +0.0058 under the old stale close; the mean difference is −0.0152 R, and 11 trades differ by more than 0.5 R. The 13 `indeterminate_evidence_gap` rows remain excluded and are reported, not imputed.
* The 120 s freshness rule is the same one that makes the 24 h / 30 h WP16 samples exclude Friday entries (stated as an availability limit there).

## Consistent populations across WP15–WP18 (management point 8)

`signal_returns.py` (the WP16–18 measurement layer) reproduces **all 7,318 horizon returns** of the independently built V3 file with 0 mismatches and agrees on all 41 missed entries.
WP16 benchmarks E and D, and every WP18 variant, are evaluated on A3's own eligible set (or, where a variant broadens the signal set, on that variant's own set with a paired same-block difference to A3);
all use one cost convention (observed p50 spread primary, p75/p90/p95/static as sensitivities), one entry convention (H4 close with the 60 s eligibility rule), one clock (UTC decision instant = H4 bar open + 4 h) and the same 5-day moving-block bootstrap.

## Other reconciliations carried from earlier phases (unchanged)

* **Control A vs B** on the identical 300-signal sample: 80 of 81 Control A determinations agree with Control B; the single difference (USDCHF 2022-05-04 17:00) is an earlier evidence gap correctly downgraded by Control B.
* **Control C** pips use pair-specific pip sizes (0.01 JPY, 0.0001 others).
* **Development/validation separation** by `periods.py`, with boundary purging (1 trade).
