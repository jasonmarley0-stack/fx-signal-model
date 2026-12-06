# Project Alpha — Stage 1 Prerequisite Acceptance (pre-execution checks)

Completed **before** the single historical screen and before any real-market return was examined. Management decisions are those in the Gate F conditional acceptance of 2026-12-06 (commit `0d8efe5` reviewed).
No real price entered any computation in this document: the data checks read stored H1 bars *inside the authorised window only* for integrity and timestamps; the MR-1 investigation and the rehearsal are synthetic.

## 1. Decisions applied

| Decision | Applied |
|---|---|
| A0 deferred until after Stage 1 | Not run. No credentials searched for, copied or used; no production access; A1–A4 remain unauthorised. |
| C-2 approved (USD-relative orientation, v1.1.0 retained) | No change; `E_cross_section` uses the v1.1.0 definition. |
| C-6 approved in principle; MR-1 bounded investigation | Done (§3). Correction **adopted** under a pre-declared rule; MR-1 is **not** diagnostic-only. The other seven hypotheses are unchanged. |
| D5 numeric limits outstanding; nominal R retained | Nothing allocated; R = D = 2.0 × ATR14 as in the specification. |
| D7 financing proxy not approved | Financing is not used anywhere in Stage 1. Economic screen is spread-only and labelled preliminary. |
| Observer V3 | No dependency, no change. |

## 2. The six bounded pre-execution corrections

| # | Condition | Implementation | Evidence |
|---|---|---|---|
| 1 | MR-1 synthetic investigation | §3; benchmark information window for MR-1 = 60 trading days (91 calendar days) | `lab/investigate_mr1.py`, `lab/results/mr1_investigation.json`, `lab/results/pipeline_validation_mr1_corrected.json` |
| 2 | Complete finite cost inputs required for an economic label | `stage1_report.MissingCostInputs`; `run_stage1` refuses; `label_hypothesis` refuses without a finite cost; parametrised tests for None/NaN/inf/0/negative/string/absent | `test_lab_stage1_report.py` |
| 3 | Reconcile missing outcome and benchmark populations; scenarios not bounds | `stage1_report.missingness`: accepted = with-d + resolved-without-benchmark + unresolved + missed-entry + excluded-boundary (asserted); scenarios d = −1R / +1R / observed, tipping mean d; wording "scenarios, not bounds" | tests |
| 4 | Absence of evidence ≠ evidence of absence; power and MDE | SE, MDE (80% power) at α = 0.05 and at the Holm strictest level 0.05/8, power at the preliminary spread cost and at 0.10 R; `absence_evidence` wording rule | tests |
| 5 | Verify data integrity, complete-day classification, boundaries, hashes | §4 | `lab/tools/stage1_prerequisites.py` → `lab/results/stage1_prerequisites.json` |
| 6 | No access to R0 / excluded evidence | Loader pushes the window into the Parquet read; `real_data_guard` needs the token **and** the exact window; cost inputs are an assumed table not derived from the excluded-period spread snapshot or S5 sample | `test_lab_stage1_report.py` (loader never materialises rows ≥ end), `test_lab_stage1_protocol.py` |

**Cost inputs.** The only observed spread evidence in the repository (`src/spreads.py`, snapshot 2026-09-11; the S5 sample of 2026-11-29…12-04) lies in the excluded period, so it is *not* used. The primary scenario is an assumed table of full spreads in pips (EURUSD 1.0, GBPUSD 1.5, USDJPY 1.2, USDCHF 1.8, AUDUSD 1.5, USDCAD 1.8, NZDUSD 2.0) with 0.5× and 2× scenarios, fixed by the analyst before any result and frozen in the protocol. It is a scenario, not evidence; every cost statement in the Stage 1 reports is preliminary, spread-only and conditional on it.

## 3. MR-1 residual benchmark bias: bounded synthetic investigation

**Question.** In synthetic null markets MR-1 showed a mean paired difference of −0.017 to −0.03 R (n ≈ 78) and, in one design, a 10.5% rejection rate. Which component carries it?

**Pre-declared rule (written into `investigate_mr1.py` before the 300 × 4 runs).** A pool variant may be adopted only if (a) it follows from the C-6 information-window principle, (b) it leaves the other seven hypotheses unchanged, (c) in every null kind its mean paired difference is within 2.5 standard errors of zero with benchmark coverage ≥ 0.95. It is never chosen for producing favourable performance on any data. If no defensible correction exists, MR-1 is diagnostic-only.

**Design.** 300 replications per null kind (H1-native random walk, with and without a common factor; daily-interpolated, with and without a common factor), 2022-01-03…2025-12-31, seven pairs; per replication the signals' own mean gross R and the paired difference under four pool exclusions (calendar days before and including the signal day).

| Null kind | n | signals' own mean R (SE) | no exclusion (Gate E) Δ | 12 days (C-6 as frozen) Δ | 61 days Δ | **91 days Δ** |
|---|---|---|---|---|---|---|
| daily_interp | 106 | +0.0030 (0.0034) | +0.0205 (z +6.1) | -0.0199 (z -5.8) | -0.0064 (z -1.9) | **+0.0043 (z +1.2)** |
| daily_interp_factor | 107 | +0.0023 (0.0036) | +0.0201 (z +5.6) | -0.0209 (z -5.7) | -0.0078 (z -2.2) | **+0.0023 (z +0.6)** |
| h1_native | 107 | +0.0032 (0.0036) | +0.0224 (z +6.1) | -0.0215 (z -5.8) | -0.0082 (z -2.2) | **+0.0017 (z +0.5)** |
| h1_native_factor | 107 | +0.0036 (0.0039) | +0.0218 (z +5.6) | -0.0219 (z -5.4) | -0.0079 (z -1.9) | **+0.0013 (z +0.3)** |

**Findings.** (i) The signals themselves are unbiased (mean R ≈ +0.003, within 1 SE of zero; 50% long). (ii) The whole residual is in the benchmark pool, and its sign flips with the exclusion width: without exclusion the pool contains the direction-determining increments (Δ ≈ +0.02, the Gate E defect); the 12-day exclusion of C-6 *over-corrects* for MR-1 (Δ ≈ −0.021, z ≈ −5.6). (iii) The reason is a conjoined signed gate: MR-1 fires only if |z3| ≥ 2 **and** |z60| < 1. Given a large 3-day move, the 60-day gate forces the earlier increments of its window to offset the move, so pool days in the preceding ≈ 57 days carry forward returns that lean in the signal's own direction, raising the benchmark and lowering Δ. C-6's statement that "magnitude-only gates are sign-symmetric" was correct for a gate read alone but incomplete for a signed gate conjoined with the direction statistic; the 60-day window is the conditioning window. (iv) Excluding the pool days whose forward window overlaps that window — `ceil((60 + 5) × 7/5) = 91` calendar days, the C-6 formula with the regime lookback — gives Δ between +0.0013 and +0.0043 R, |z| ≤ 1.2 in every null kind, coverage 1.0. All three adoption criteria hold; the 91-day value is not a free parameter (it is the C-6 formula evaluated at the gate's own lookback) and was not scanned for.

**Other hypotheses.** Signed gates and their windows: TC-1 z20 (direction lookback 20: covered), TC-2 z60 trend gate (direction lookback 60 covers the 5-day pullback inside it), VB-1 21-day channel (covered; the ATR-ratio compression gate is sign-free), VB-2 same-day TR/CLV, RS-1 and SS-1/SS-2 use other benchmarks. Sign-free gates (true-range ratios, expansion multiples, sigma normalisers) do not condition the sign of past increments under reflection symmetry and need no exclusion. In the 200-replication null pipeline study the other seven hypotheses' mean Δ was at most 0.014 R in magnitude in any null kind (largest: VB-1 −0.014 at n ≈ 70, VB-2 +0.010, TC-2 −0.006; SS-2's +0.008–0.009 under the daily-interpolated generator was the generator artefact explained in the Stage 0 validation report, and is +0.000/−0.001 under the H1-native null). With replication standard errors of 0.007–0.01 R these are within noise.

**End-to-end check with the correction (200 reps per null kind, B = 499; trend control 66 reps):**

| Null kind | mean Δ before | rejection before | mean Δ after | **rejection after** | coverage |
|---|---|---|---|---|---|
| null_iid | -0.019 | 5.5% | +0.0033 | **3.5%** | 1.00 |
| null_common_factor | -0.023 | 10.5% | +0.0006 | **6.0%** | 1.00 |
| null_h1_native | -0.017 | 7.5% | +0.0069 | **5.5%** | 1.00 |
| null_h1_native_factor | -0.030 | 6.5% | -0.0031 | **7.0%** | 1.00 |

(Monte-Carlo SE of a rejection rate ≈ 1.5 points; the 7.0% cell is 1.3 SE above 5%.) In the persistent-drift control market MR-1 still rejects with a negative sign (Δ -0.36 R), the expected behaviour of a reversal rule against a trend.

**Consequences.** MR-1 keeps its place in the Holm family of eight and is eligible for classification like the others. At n ≈ 78 per synthetic window it will often be INCONCLUSIVE_UNDERPOWERED (n ≥ 150 is required), which is a statement about sample size, not about the rule.

**Limits of the investigation.** Synthetic nulls only; a positive-control market with a genuine 3-day reversal was not built, so the *power* of the corrected benchmark is not validated beyond the MDE arithmetic; the 91-day pool shrinks the candidate set for signals late in a half-year (pool ≥ 20 was met for 100% of synthetic signals, real-data coverage is reported at run time).

## 4. Historical dataset verification (stored H1, authorised window only)

Window `[2021-12-05 00:00, 2026-06-05 00:00) UTC`. Loader filter pushdown: rows at or after the end are never materialised. Output: `lab/results/stage1_prerequisites.json`.

| Pair | Rows | First bar (UTC) | Last bar (UTC) | Sorted / unique / hour-aligned | NaN / non-positive | OHLC violations | Max |bar log return| | Manifest chunks compared (mismatches) | COMPLETE | HOLIDAY_CLOSED | INVALID |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AUDUSD | 28,000 | 2021-12-05T22:00 | 2026-06-04T23:00 | yes | 0/0 | 0 | 0.0197 | 108 (0) | 1162 | 4 | 9 |
| EURUSD | 28,005 | 2021-12-05T22:00 | 2026-06-04T23:00 | yes | 0/0 | 0 | 0.0173 | 108 (0) | 1163 | 4 | 8 |
| GBPUSD | 28,005 | 2021-12-05T22:00 | 2026-06-04T23:00 | yes | 0/0 | 0 | 0.0369 | 108 (0) | 1163 | 4 | 8 |
| NZDUSD | 28,009 | 2021-12-05T18:00 | 2026-06-04T23:00 | yes | 0/0 | 0 | 0.0179 | 108 (0) | 1161 | 4 | 10 |
| USDCAD | 28,006 | 2021-12-05T22:00 | 2026-06-04T23:00 | yes | 0/0 | 0 | 0.0107 | 108 (0) | 1164 | 4 | 7 |
| USDCHF | 28,001 | 2021-12-05T22:00 | 2026-06-04T23:00 | yes | 0/0 | 0 | 0.0185 | 108 (0) | 1163 | 4 | 8 |
| USDJPY | 28,005 | 2021-12-05T22:00 | 2026-06-04T23:00 | yes | 0/0 | 0 | 0.0273 | 108 (0) | 1163 | 4 | 8 |

* **Integrity.** All seven series are sorted, unique and hour-aligned with no NaN, no non-positive price and no OHLC inconsistency; the largest single-bar move is 3.7% (GBPUSD); no bar exceeds 2% except in GBPUSD and USDJPY history (counts in the JSON).
* **Manifest reconciliation.** For all 108 acquisition chunks per pair lying wholly inside the window, stored rows equal the manifest's `row_count` (0 mismatches). Chunks straddling the window end were not compared (their outside rows are not read).
* **Boundaries.** Last loaded bar of every pair is 2026-06-04 23:00 UTC (< 2026-06-05 00:00). Signals additionally need decision → nominal exit + 96 h inside the window (purge). `NZDUSD` carries two stray bars in the Sunday closure before the first trading day (2021-12-05 18:00 and 20:00 UTC); they precede the first trading-day label and affect no day.
* **Complete-day classification.** Per pair 1,161–1,164 COMPLETE days, 4 HOLIDAY_CLOSED (2024-12-25, 2025-01-01, 2025-12-25, 2026-01-01), 7–10 INVALID_DATA_LOSS days (listed per pair in the JSON). The common INVALID labels are 2022-05-12, 2022-08-29, 2022-12-26, 2023-01-02, 2023-12-25, 2024-01-01 and the partial window-edge label 2026-06-05 (bars 21:00–23:00 UTC on 2026-06-04 only); pair-specific ones are 2022-05-05, 2022-06-27 and 2024-02-12. Per the amended rule they enter the index as NaN and no signal uses a lookback containing them (coverage cost reported in the Stage 0 decision register §5).
* **Specifications.** All 18 specification files match `ALPHA_SPECIFICATION_MANIFEST.md`; every v1.1.0 `supersedes` hash matches the preserved v1.0.0 bytes (0 mismatches). The v1.1.0 files are unchanged by Stage 1.

## 5. Implementation rehearsal (synthetic prices on real timestamps)
`lab/tools/stage1_rehearsal.py` ran the full pipeline for all eight hypotheses on the real in-window slot structure with *synthetic* hourly random-walk prices (real prices were discarded on load): no crash, outcome and benchmark coverage 0.99–1.00 for every hypothesis, all statistical statuses OK, wall time under 10 s at B = 499. It examined no real return and its numbers are not reported as results.

## 6. Freeze
| Artefact | SHA-256 |
|---|---|
| `alpha_phase0a/lab/stage1_protocol_v1.json` | `8e161d06a117aaa5865d5c602d376b78b070e1e848237b40e014feea17d3d2f8` |
| `alpha_phase0a/lab/stage1_frozen_v1.json` (hashes of 26 artefacts the run must not change: strategies, benchmarks, statistics, daily/calendar/PIT/measurement code, screening and reporting code, loader, holiday calendar, spec registry, nine v1.1.0 specification files, the protocol) | `98e35a8ec05dca6a3f670986a7dab4a81d3258b6bb48f12ad6393d7fae886010` |

The run driver recomputes these hashes and aborts on any difference. The commit that enables the real-data load changes only `real_data_guard()` in `boundaries.py` and adds the driver and its tests (verified by `git diff --stat` in the evidence manifest).

## 7. Tests
`.venv/bin/python -m pytest alpha_phase0a/tests -q` → see the Stage 1 functional acceptance report for final counts. New in this stage: reporting functions, missingness reconciliation, cost-input refusal, loader window restriction, protocol/freeze integrity, MR-1 direction lookback.

## 8. Limitations carried into Stage 1
Spread inputs are assumed, not observed; MR-1's corrected benchmark has no positive-control power validation; the 91-day pool shrinks pools late in each half-year; the mean-difference residuals of the other seven hypotheses were judged noise at 200 replications (SE ≈ 0.007–0.01 R); INVALID-day coverage loss of roughly 10–14% for long lookbacks remains.
