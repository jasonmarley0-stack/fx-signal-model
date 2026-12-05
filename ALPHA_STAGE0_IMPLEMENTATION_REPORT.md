# Project Alpha — Stage 0 Implementation Report (Gate F)

Stage 0 is the bounded, **synthetic-fixture-only** implementation of the screening pipeline for the eight approved hypotheses (TC-1, TC-2, MR-1, VB-1, VB-2, RS-1, SS-1, SS-2), specification version 1.1.0.
No hypothesis has been executed on real market data. `lab/boundaries.real_data_guard()` raises unconditionally and `stage1.load_real_market` calls it; both are tested. No production, V2/V3 (Signal IQ) or Observer code is modified or imported.

## 1. Package layout (`alpha_phase0a/lab/`, ≈ 1,700 source lines; tests ≈ 1,700)

| Module | Purpose |
|---|---|
| `calendar_ny.py` | NY trading-day clock (17:00→17:00 America/New_York, labelled by end date), weekly closure, nonexistent/ambiguous local-time rejection, hourly slot expectation |
| `daily.py` | Complete daily-bar construction from H1; per-pair classification COMPLETE / HOLIDAY_SHORTENED / HOLIDAY_CLOSED / INVALID_DATA_LOSS (invalid days stay in the index as NaN, never imputed); `HolidayCalendar` (`data/holiday_calendar_v1.json`); `TradingCalendar` (weekday-date exit scheduling, closed-all-day labels skipped) |
| `pit.py` | Point-in-time views: `MarketData.view(as_of)` returns a `PITView` that exposes only daily bars whose day has ended and H1 bars whose full hour has elapsed; `PITViolation` otherwise |
| `signals.py` | Frozen `Signal` record; DST-mismatch flag; pair-lock (outcome-independent, C-1) |
| `strategies.py` | Eight pure signal functions and the decision/entry/exit schedule; fresh-signal rule with defined S_{d-1} (C-3) |
| `boundaries.py` | Sample window, purge rule, `R0AccessError`, `RealDataNotAuthorised` |
| `execution_s1.py` | Stop-free fixed-horizon measurement; closure evidence; outcome categories |
| `benchmarks.py` | E_timing (with the C-6 information-window exclusion), E_placebo_window, E_permutation, E_cross_section (USD-relative, C-2) |
| `scan.py`, `stage1.py` | Hypothesis scan; paired differences, bootstrap test, Holm family of 8, labels; evidence of missingness bounds |
| `stats.py` | Block length rule, null-centred paired circular moving-block bootstrap, ESS, sensitivity lengths, fragility rule, Holm/BH, benchmark Monte-Carlo noise |
| `evidence.py` | Deterministic exports (canonical JSON, no timestamps), code/spec hashes, run manifest |
| `costs_interface.py` | Stage 2 `SpreadModel`, `FinancingModel`, `StopRule` protocols; `net_r` raises `NotImplementedStage2` |
| `synthetic.py` | Synthetic H1/daily markets (random walk, trend, factor, gaps) with exact daily OHLC reproduction |
| `validate_stats.py`, `validate_pipeline.py` | Simulation studies reported in `ALPHA_STATISTICAL_METHOD_VALIDATION.md` |
| `tools/derive_holiday_calendar.py`, `tools/coverage_impact.py` | Data-quality tools (bar timestamps and day status only; no signal/return) |
| `../a0_probe.py` | A0 provider probe (blocked, see its report) |

## 2. Requirement → implementation → evidence

| Stage 0 requirement | Implementation | Tests |
|---|---|---|
| Point-in-time views | `pit.py` | `test_lab_strategies.py::test_pit_view_refuses_to_expose_the_future` (raises `PITViolation` on unfinished days/hours) |
| Complete daily-bar construction | `daily.py` | holiday vs data-loss classification, partial-holiday INVALID, no imputation, 7-label calendar |
| Eight pure signal functions | `strategies.py` | hand-computed fixtures per formula; differential tests against independent reference implementations; warm-up edge cases |
| Entry eligibility and position lock | `signals.apply_pair_lock`, `execution_s1.measure` | overlapping-trade lock, outcome-independent lock set (C-1) |
| Stop-free fixed-horizon measurement | `execution_s1.py` | entry within 60 s, exit freshness 120 s, closure-delayed exit with 96 h look-ahead, MISSED_ENTRY only with closure evidence |
| Four primary benchmarks | `benchmarks.py` | seeded determinism, pool size rules, own-day and information-window exclusion, mismatch-week windows (9 admissible placebo windows), USD-relative orientation |
| Multiple-testing and dependence-aware reporting | `stats.py`, `stage1.py` | Holm/BH with missing p = 1, null-centred paired test, ESS vs trade/cluster count, overlapping-CI is not a test |
| Evidence exports, reproducible manifests | `evidence.py` | two runs byte-identical; manifest hashes recompute |
| Future-perturbation invariance | `test_lab_strategies.py`, `test_lab_benchmarks.py` | for each of the 8 strategies and each benchmark, altering data after the decision/exit instant changes nothing |
| Missing observations, closures, timestamp boundaries, overlapping trades, warm-up, seeded comparisons | across the lab tests | listed in §3 |
| Synthetic winning/losing/null/dependent datasets | `test_lab_pipeline.py` | TC-1 PASS (trend market), TC-2 REJECT_REVERSE_EFFECT (same market), null does not pass, clustered-d size and ESS, missingness, below-cost |
| Alpha V3 control parity (isolated) | `test_alpha_v3_control_parity.py` | 1,897 rows, categories, 1,154/567 periods, means +0.0195 / −0.0239, file SHA-256 pinned; does not execute any lab code |
| Stage 2 interfaces only | `costs_interface.py` | `net_r` raises; no cost computed |

## 3. Boundary conditions covered by tests
DST-mismatch weeks (London−New York offset ≠ 5 h) for entry/exit instants and SS-1/SS-2 windows; listed holiday closures (shortened, closed, and with extra pair-specific gaps); the 17:00 NY day boundary on both sides of both US DST changes; weekly-closure boundaries; weekly closure exits (closure-delayed with evidence; without evidence UNRESOLVED_EXIT_GAP); missing entry bar with and without closure; insufficient warm-up (no signal, no imputation); an INVALID day inside a lookback (no signal); overlapping trades on a pair (lock); nonexistent/ambiguous local times (raise); constant, short-span and single-day-cluster series in the bootstrap (explicit DEGENERATE_* / INSUFFICIENT_N statuses, p-value NaN).

## 4. Defects found and fixed during Stage 0 (disclosed)
1. **E_timing leakage (C-6)** — the benchmark pool contained the price changes that set the signal direction; TC-1 on a random walk showed Δ ≈ −0.106 R and 50% rejection. Fixed by an information-window exclusion; **requires management confirmation**.
2. Floating-point zero-variance (constant series gave sigma ≈ 1e-18, bootstrap variance ≈ 1e-34) was not treated as degenerate. Fixed with relative tolerances; both covered by tests.
3. Test-side mistakes found by differential testing (reference implementation dropped NaN via Python `max`; wrong Holm expectation; short-span test collapsing to a single block) — corrected in the tests, not the code, and documented.
4. Synthetic intraday paths were linear (SS-1 d_i ≡ 0); a seeded Brownian-bridge noise term was added.
5. `.gitignore` pattern `output/` would have excluded validation results; results moved to `lab/results/`.

## 5. Commands (from the repository root)
```bash
python3 -m venv .venv && .venv/bin/pip install -r alpha_phase0a/requirements.txt
.venv/bin/python -m pytest alpha_phase0a/tests -q            # full suite
.venv/bin/python alpha_phase0a/spec_registry.py --render     # regenerate the rendered specifications
.venv/bin/python alpha_phase0a/amend_specs_v110.py           # regenerates the v1.1.0 JSON (do not run casually: rewrites hashes)
.venv/bin/python -m alpha_phase0a.lab.validate_stats --reps 2000 --B 999
.venv/bin/python -m alpha_phase0a.lab.validate_pipeline --reps 200 --procs 5
.venv/bin/python alpha_phase0a/a0_probe.py --dry-run
```
`oandapyV20` is imported only by modules that acquire data (`src/data/oanda.py` via `data_platform.py`) and by `a0_probe._real_fetch`. Without it, exactly four pre-existing test modules (`test_asof_candles`, `test_data_platform`, `test_signal_returns`, `test_wp18_variants`) are not collected; `conftest.py` reports exactly which ones and why, so this is visible rather than silent.

## 6. Remaining limitations
- No real-data execution; all pipeline behaviour is evidenced on synthetic markets whose properties were chosen by the authors (the fixtures illustrate labels; they are not evidence of size).
- Daily-bar INVALID rule removes ≈ 10–14% of decision days for long lookbacks (decision register §5).
- C-2 and C-6 await confirmation; the C-6 exclusion covers only the direction lookback.
- Stage 2 (costs, financing, stops) is interfaces only; the financing proxy is ungraded and not point-in-time (decision register §4).
- Stage 3 and Stage 4 logic is specified but not implemented as code beyond the stopping-rule simulation.
- The A0 probe is blocked (no credentials).
- Observer integration is requirements-only (branch unavailable).
- Block-bootstrap size is 5–6.6% in the validated settings with mild over-rejection for persistent directions at n ≈ 75 (see validation report); real data may be less benign.
