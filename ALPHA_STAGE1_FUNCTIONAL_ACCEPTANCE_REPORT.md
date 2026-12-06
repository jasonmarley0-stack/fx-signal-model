# Project Alpha — Stage 1 Functional Acceptance Report

Scope: the reviewed real-data loader/guard change, the pre-execution corrections, and the single historical screen. Independent acceptance of the *market-behaviour findings* is Gate G and is not asserted here.

## 1. Requirements and evidence
| # | Requirement (Gate F conditional acceptance) | Status | Evidence |
|---|---|---|---|
| 1 | Bounded synthetic MR-1 investigation before real-data execution; no benchmark rule chosen for favourable performance | Met | `alpha_phase0a/lab/results/mr1_investigation.json`, `pipeline_validation_mr1_corrected.json`; `ALPHA_STAGE1_PREREQUISITE_ACCEPTANCE.md`. Four rule variants compared on H1-native nulls; the principled sign-conditioning window adopted. MR-1 kept in the family of eight (not diagnostic-only) |
| 2 | Complete, finite cost inputs for every pair before an economic PASS | Met | `Stage1Config.require_complete_costs`; `label_hypothesis` raises `MissingCostInputs`; tests in `test_lab_stage1_report.py`, `test_lab_pipeline.py` |
| 3 | Missingness reconciled; ±1R labelled as scenarios | Met | `stage1_report.missingness`; statistical analysis §7 |
| 4 | Absence of evidence distinguished from evidence of absence; power and MDE per hypothesis | Met | `absence_evidence`, `mde_*`, `power_*` columns; statistical analysis §4–5 |
| 5 | Dataset integrity, complete-day classification, sample boundaries, specification hashes verified | Met | `alpha_phase0a/lab/results/stage1_prerequisites.json`; fingerprints in `run_manifest.json` (last bar 2026-06-04 23:00 UTC for every pair) |
| 6 | Benchmark windows, returns and costs cannot access R0 or excluded evidence | Met | Parquet row-filter pushdown (rows at/after 2026-06-05 are never materialised); guard requires token and exact window; test refusing R0/excluded/shifted windows; no excluded-period spread used (`test_lab_stage1_protocol.py`) |
| 7 | Methodological corrections frozen and hashed before any real result | Met | Commit `bbb0afd` (commit A): 26 artefact hashes in `stage1_frozen_v1.json`; the driver aborts on any mismatch (tested) |
| 8 | Guard lifted by a minimal reviewed change that alters no strategy, parameter, benchmark, seed or methodology | Met | Commit `515b724` (commit B) touches only `boundaries.py::real_data_guard`, the driver and its tests; all 26 frozen hashes verify at B |
| 9 | Single predefined run of all eight; window [2021-12-05, 2026-06-05); Holm family of 8 | Met | `output_stage1/run_manifest.json`; `ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv` |
| 10 | All required per-hypothesis quantities reported | Met | CSV columns (107) and the comparative report; where a quantity is undefined for a hypothesis the cell is blank/`–` |
| 11 | PASS and PASS_FRAGILE reported separately; no approval implied | Met | Comparative report §1 (both: none) |
| 12 | Regression suite executed; results reproduced | Met | §2 below |
| 13 | No Stage 2, acquisition, candidate selection, reserve or prospective access; no production/V2/V3/Observer change | Met | `git diff --stat 0d8efe5..HEAD` shows changes only under `alpha_phase0a/`, the root `ALPHA_*` documents and the spec manifest |

## 2. Tests and reproduction
* Full suite with oandapyV20 present: **307 passed**. Without oandapyV20 (stub that blocks the import): **275 passed**, with four modules (`test_asof_candles.py`, `test_data_platform.py`, `test_signal_returns.py`, `test_wp18_variants.py`) reported as not collected, as at Stage 0.
* New in Stage 1: `test_lab_stage1_report.py` (20), `test_lab_stage1_protocol.py` (8), `test_lab_stage1_driver.py` (9), and updated pipeline tests.
* Reproduction: `python -m alpha_phase0a.lab.run_stage1_historical --out <new dir> --reproduce alpha_phase0a/output_stage1` printed `REPRODUCTION IDENTICAL`; `run_manifest.json` is byte-identical between the original run and the reproduction. No wall-clock value is recorded.

## 3. Observations about the run itself
* Run time about 17 s. 4,972 signals evaluated in the evidence CSV (one row per accepted signal).
* All eight hypotheses reached a statistical status of `OK`; no `DEGENERATE_*`, `INSUFFICIENT_N` or `SPAN_SHORT_FOR_BLOCK` status occurred.
* Outcome coverage ≥ 0.9994 and benchmark coverage ≥ 0.971 for every hypothesis (gate 0.95).
* No material implementation defect was identified after execution, so no stop-for-review condition arose. One semantic issue (label wording `REJECT_NO_EFFECT`) is recorded in the decision register for management and does not affect any number.

## 4. Known limitations
* Costs are assumed spread scenarios (spread-only, preliminary); no financing, slippage or observed-spread evidence.
* Daily-family samples are small (59–206 signals; ESS 42–149); only SS-1, SS-2 and RS-1 have informative power at economically small effect sizes.
* The package excludes the stored Parquet market data (size and licensing); the run needs the local data under `alpha_phase0a/data_platform/parquet/` and verifies its fingerprints against `run_manifest.json`.
* The tests that need oandapyV20 (four modules) are not collected where that package is absent.
* Gate G (independent acceptance) has not been performed.
