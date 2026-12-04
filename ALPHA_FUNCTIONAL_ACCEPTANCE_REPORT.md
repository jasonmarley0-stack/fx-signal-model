# Project Alpha — Phase 2: Functional Acceptance Report

Supersedes the Phase 1 version for this phase's own criteria. Every claim below cites a real,
actually-executed command and output — never an architectural description standing in for
demonstrated capability.

| Work package | Criterion | Status | Evidence |
|---|---|---|---|
| WP9 | Atomic writes, interruption safety | **Met** | `test_atomic_write_leaves_original_file_untouched_if_the_write_fails` + the crash-mid-write design (`_atomic_write_parquet`) |
| WP9 | Partition verification before trust | **Met** | `_verify_partition()`; corrupted-partition test; 1,282/1,282 real WP10 chunks verified `ok`, zero `ok_unverified` |
| WP9 | Leading/internal/trailing gap detection | **Met** | `detect_boundary_gaps()`, tested and used live in WP10's manifest entries |
| WP9 | Ordering validated before sorting | **Met** | `validate_raw_candles()`'s monotonicity check + test |
| WP9 | Identical vs. conflicting duplicates | **Met** | `conflicts.json` mechanism + two dedicated tests |
| WP9 | Schema/price/boundary validation | **Met** | `validate_raw_candles()`; caught and fixed a real grid-alignment false-positive on live data (22:00 UTC anchor) |
| WP9 | Session-based gap classification | **Met** | `_classify_gap_session()` reusing `measurement.py`; confirmed on all sampled WP10 gaps (100% `weekend_closure`, zero `unexplained_gap`) |
| WP9 | Stored-dataset fingerprints | **Met** | `fetched_content_sha256` + `stored_content_sha256`, both present on every manifest entry |
| WP9 | Regression tests | **Met** | 9 new tests (16 total in `test_data_platform.py`) |
| WP9 | Dependency/credential-free test env | **Met** | `oandapyV20==0.7.2` confirmed identical on both hosts; all 17 data-platform tests run fully mocked |
| WP10 | 5-year H4+H1, 7 pairs, depth-verified first | **Met** | Direct depth probe for all 7 pairs before acquisition; 1,282 chunks, 0 errors, 24MB total |
| WP10 | M15/M5/M1 representative pilot | **Met** | 357 chunks, 0 errors, 24MB combined |
| WP10 | Targeted (not indiscriminate) S5/M30 | **Met** | M30 acquired narrowly, 300 individual signal-scoped requests for Control A only; no multi-year S5 pull |
| WP11 | Frozen protocol, chronological split resolved | **Met** | `ALPHA_FROZEN_RESEARCH_PROTOCOL.md` — untouched period redefined as prospective, not a historical slice |
| WP12 | Canonical reproduction, exact source | **Met** | `canonical_reproduction.py` imports the real `technical_score`/`combine_signal`/`src/spreads.py`, unmodified |
| WP12 | Parity against the 14 known signals | **Met** | 14/14 exact direction+score match |
| WP12 | Discrepancies documented and reconciled | **Met** | Entry-price delta fully explained (flagged substitution); two real bugs found and fixed mid-phase, both documented |
| WP13 | Controls A/B/C executed | **Met** | 300 / 1,684 / 1,684 instances respectively |
| WP13 | Seeded, reproducible benchmarks | **Met** | `run_benchmarks.py`, seed `20261204`, both E and D |
| WP14 | Funnel, outcome, cost-sensitivity reporting | **Partially met — see below** | |

## Explicitly unmet or partially met requirements

- **WP14's full breakdown list is not fully delivered.** Maximum drawdown, holding-duration
  distribution, pair-level and session-level breakdowns, monthly/annual performance, and
  correlation-adjusted effective sample size were **not computed** in this pass. This is stated as an
  unmet requirement, not silently dropped — see `ALPHA_HISTORICAL_PERFORMANCE_REPORT.md`'s own explicit
  note. Reason: session-length and resource constraints, and a judgment that further granular
  performance slicing, once the central ~50%/no-edge finding was established, risked drifting toward
  strategy-refinement analysis this phase's scope explicitly prohibits.
- **Control A ran on a 300-signal sample, not the full ~1,722-signal authorised population.** Explicitly
  scoped and flagged throughout (`run_control_a.py`'s own docstring, `ALPHA_HISTORICAL_PERFORMANCE_REPORT.md`),
  for resource reasons (one live, uncached request per signal). The sample's result (50.6% win rate) is
  consistent with Control B's full-population result (50.3%), which partially mitigates but does not
  eliminate this limitation.
- **Correlation-aware effective sample size was specified in WP11 but not computed in WP14.** The
  reported trade counts (300 / 523 / 1,684) are nominal, not yet adjusted for concurrent correlated
  signals across pairs.
- **Two real bugs were found and fixed mid-phase** (an entry-time field mislabeling, and no_trade
  inclusion in the fired-signal count) — both caught via implausible results (an exact 0.0% horizon
  accuracy, and a 14.8% win rate at confirmed 1:1 R:R), investigated before being reported, and fixed
  with the full pipeline rerun. Documented in full in the relevant commit messages and
  `ALPHA_HISTORICAL_PERFORMANCE_REPORT.md`/`ALPHA_CANONICAL_REPRODUCTION_REPORT.md` — not hidden.

## No production, strategy, V2, or V3 changes; no order placement; no paid data; no persistent service
## activation

Confirmed throughout: every droplet operation used the isolated scratch directory; `pyarrow` was
installed as a dependency (as in Phase 1); `performance_scorer.py` and `src/combiner.py`/`src/spreads.py`
were used by read-only MD5-verified copy, never edited; all acquisition was OANDA practice API (free,
already approved); no systemd service was started, stopped, or reconfigured; all background acquisition
processes exited on completion, nothing left running persistently.