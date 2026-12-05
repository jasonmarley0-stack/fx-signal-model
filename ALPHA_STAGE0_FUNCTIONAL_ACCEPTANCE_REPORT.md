# Project Alpha — Stage 0 Functional Acceptance Report (Gate F)

Every "Met" cites an executed command or a committed artefact. **Stopping at Gate F.** No alternative-hypothesis backtest, candidate selection, optimisation, prospective-evidence access, production or V2/V3 change, order or paid-data purchase was performed.

## 1. Gate E conditions and Stage 0 scope

| Item | Criterion | Status | Evidence |
|---|---|---|---|
| D1 | All 8 hypotheses approved; Holm over 8; no parameter change | **Met** | `test_v110_changes_no_substantive_hypothesis_parameter_or_signal`; Holm family padded to 8 (`test_winning_dataset_passes_after_holm_over_family_of_eight`) |
| D2 | A0 probe executed and recorded | **NOT MET — blocked** | No practice credential in the environment; 0 of 14 requests made; `ALPHA_A0_PROVIDER_PROBE_REPORT.md`, `output_stage0/a0_probe_result.json` |
| D3 | Freeze-instant-only counting; R0 sealed | **Met (design + guard)** | amendment 9, `R0AccessError` tests |
| D4 | Strategy-independent Observer interface; no Observer change | **Met with limitation** | `ALPHA_OBSERVER_INTERFACE_REQUIREMENTS.md`; Observer branch not available, so all Observer cells UNKNOWN |
| D5 | 1R sizing; risk measures; numeric limits before nomination | **Partially met** | measures defined; **numeric limits are management's to set** |
| D6 | Thresholds unchanged | **Met** | `test_v110_retains_the_three_qualification_thresholds` |
| D7 | Financing sources verified, proxy not presented as observed | **Met as verification; proxy unfit** | decision register §4 (GBP series stale; mixed rate types; no point-in-time evidence) |
| D8 | A3 control not modified | **Met** | `test_alpha_v3_control_parity.py` (SHA-256 pinned, 5 tests); Phase 3 files untouched |
| D9 | ≤ 2 concurrent candidates; cumulative ledger | **Met** | hypothesis register ledger; 0 candidates |
| D10 | Synthetic fixtures only | **Met** | `real_data_guard`, `test_real_market_loading_is_refused` |
| Amendments 1–13 | Implemented/specified/versioned/hashed | **Met** (6, 7, 11 and 13 are specification or interface only; Stage 2/3 code not built) | decision register §2; `*_v1.1.0.json`; manifest |
| Clarifications C-2, C-6 | Management confirmation | **OPEN** | decision register §3 |

## 2. Stage 0 deliverable checklist

| Required component | Status | Evidence |
|---|---|---|
| Point-in-time views | Met | `pit.py`; PIT tests |
| Complete daily-bar construction | Met | `daily.py`; holiday/data-loss tests |
| Eight pure signal functions | Met | hand fixtures + differential tests against reference implementations |
| Entry eligibility and position lock | Met | `test_pair_lock_*` |
| Stop-free fixed-horizon measurement | Met | `test_lab_execution.py` (14) |
| Four primary benchmarks | Met | `test_lab_benchmarks.py` (16) |
| Multiple-testing and dependence-aware reporting | Met | `test_lab_stats.py` (13); validation report |
| Evidence exports and reproducible manifests | Met | determinism test; `run_manifest.json` form |
| Hand-computed fixtures for every formula | Met | strategies, placebo step, cross-section, constants |
| Future-perturbation invariance (each strategy and benchmark) | Met | `test_signals_are_invariant_to_*`, benchmark dependence tests |
| Missing observations, closures, timestamp boundaries, overlapping trades, warm-up, seeded comparisons | Met | §3 of the implementation report |
| Synthetic winning, losing, null, dependent datasets | Met | `test_lab_pipeline.py` (12) |
| Alpha V3 historical-control parity (isolated) | Met | 1,897 rows reproduced from the stored file; categories and period means match Gate D |
| Stage 2 interfaces only | Met | `costs_interface.py` |

## 3. Test results
Command: `.venv/bin/python -m pytest alpha_phase0a/tests -q`.
- Development checkout with `oandapyV20` installed: **270 passed**.
- Clean extraction of `PROJECT_ALPHA_STAGE0_ACCEPTANCE.zip` into an empty directory (no Parquet data) with `oandapyV20` installed: **270 passed**.
- Clean extraction with `oandapyV20` absent (as in management's verification): **238 passed, 4 modules not collected** (`test_asof_candles`, `test_data_platform`, `test_signal_returns`, `test_wp18_variants`; they import the optional acquisition package at module level). The pytest header and summary name them; this matches management's own observation of 4 uncollected modules. All Stage 0 tests, the A0 probe tests and the V3 control parity test are collected in this environment (the probe imports `oandapyV20` lazily).
Failures: none unless listed in §4.

## 4. Unmet, partially met, or limited — stated explicitly
1. **A0 is blocked** (no credential). No provider evidence on bid/ask availability exists.
2. **Real-data behaviour is unknown.** Synthetic fixtures show the code does what the specification says; they cannot show any hypothesis has an effect, and the fixtures that illustrate PASS/REJECT were chosen by the authors.
3. **C-6 changes the E_timing benchmark** (found by validation); it needs management confirmation; residual dependence of non-direction gates is untested.
4. **C-2** (USD-relative direction in E_cross_section) needs confirmation.
5. **Roughly 10–14% of decision days are unavailable for long lookbacks** because unexplained/partial-holiday gaps are INVALID by rule.
6. **Financing proxy unfit** for historical use as it stands (decision register §4); Stage 2 is interfaces only.
7. **Stage 3/Stage 4 are specified, not coded**; the stopping rule is evidenced by simulation only, at a scaled ESS target of 250.
8. **Statistical validation** shows nominal size in the tested designs (≈ 4.9–6.6%), with mild over-rejection for persistent direction at n ≈ 75; power at n ≈ 120 is 17% / 55% / 88% for effects 0.12 / 0.23 / 0.35 R. Full-pipeline numbers are in `ALPHA_STATISTICAL_METHOD_VALIDATION.md`.
9. **Observer** requirements are written without sight of the branch; compatibility is unknown.
10. **D5 numeric risk limits** are not set.
11. Parquet market data are not in the zip (size); tools that need them (`derive_holiday_calendar`, `coverage_impact`) are documented but not runnable from the package. Their outputs are included.

## 5. Errors found and corrected (documented, not hidden)
E_timing leakage (C-6); float-zero variance handling; three test-construction errors; linear synthetic intraday paths; gitignore pattern hiding results; the first stopping simulation was degenerate (target ESS 40 met at month 6) and was superseded by a re-run at target ESS 250.

## 6. Safeguards
No production droplet access; no production credentials; no OANDA request; no V2/V3 (Signal IQ) or Observer modification; no order; no paid data; no persistent service; R0 and the excluded period not read; real-data execution of the eight hypotheses blocked by code. Real data were read for two data-quality tools only (bar timestamps/OHLC status inside the sample window; no signal or return computed).
