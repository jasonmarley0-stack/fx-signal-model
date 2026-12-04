# Project Alpha — Functional Acceptance Report

Per the mandatory requirement to demonstrate capabilities rather than claim component-level completion.
Every item below links to a specific, actually-executed command and its real output — never a mock
provider or architectural description standing in for functionality, except where explicitly marked.

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | All 14 recent signals recalculated using strictly point-in-time features | **Met** | `ALPHA_CORRECTED_MARKET_REGIMES.csv` (WP1); `alpha_phase0a/rerun_asof_pre_entry.py` + `recompute_regimes_corrected.py`, run against real OANDA data for all 14 signals |
| 2 | Future candle information cannot influence pre-entry features | **Met** | `test_future_close_price_cannot_influence_eligible_bars_atr` — injects an absurd (50.0 vs. real ~1.0) price into the excluded look-ahead candle and asserts the computed ATR is unaffected |
| 3 | Chronological first-barrier evaluation | **Met** | `measurement.chronological_first_barrier()` + WP2A hardening (`indeterminate_earlier_evidence_gap`, same-candle ambiguity as its own state); `test_barrier_touch_preceded_only_by_weekend_closure_is_still_resolved` and `test_later_target_touch_is_indeterminate_if_an_earlier_unexplained_gap_exists` |
| 4 | Correct handling of partial observation windows | **Met** | `classify_window()`'s `pending` state (signal_13, horizon not yet elapsed) and `missed_entry` state (signal_7, no fillable quote within tolerance) — both real, independently verified classifications from `ALPHA_CORRECTED_RECENT_TRADE_FORENSICS_V2.csv` |
| 5 | Correct handling of same-candle ambiguity | **Met** | `indeterminate_same_candle_ambiguity` state, never folded into `resolved`; `test_same_candle_ambiguity_is_not_reported_as_resolved` |
| 6 | Actual historical provider retrieval | **Met, live-demonstrated** | `data_platform.py acquire --pair EURUSD --granularity H4 --start 2026-11-01 --end 2026-11-11` against the real OANDA practice API on the droplet → 43 real bars |
| 7 | Persistent dataset storage | **Met, live-demonstrated** | Same run, written to partitioned Parquet; confirmed present and queryable after the process exited |
| 8 | Interrupted acquisition followed by successful resumption | **Met, live-demonstrated** | A real 3-chunk GBPUSD H1 acquisition killed mid-run with `timeout 3` (not a mock) after 2 of 3 chunks; rerunning the identical command produced `1 ok, 2 skipped_already_acquired` |
| 9 | Duplicate acquisition without duplicate stored records | **Met, live-demonstrated** | Same EURUSD H4 range acquired twice; second call reported `0 ok, 1 skipped_already_acquired`; `validate_dataset` confirmed `duplicate_timestamps: 0` |
| 10 | Retrieval of stored data for a specified pair, timeframe and date range | **Met, live-demonstrated** | `query_range('EURUSD', 'H4', 2026-11-03, 2026-11-05)` returned exactly the matching real OHLCV rows |
| 11 | Automated dataset validation and manifest generation | **Met, live-demonstrated** | `validate_dataset()` correctly identified the real weekend-closure gap in the EURUSD sample without being told where to look; `manifest.json` (25 entries after the demonstrations) is reproducible JSON with no credentials in it |
| 12 | Successful acquisition and validation of the seven-pair pilot dataset | **Met** | `ALPHA_PILOT_DATA_VALIDATION_REPORT.md` — 385 bars/pair × 7 pairs, 0 duplicates, monotonic, 12 correctly-classified weekly closures per pair, 0 request errors |

## Explicitly distinguishing real functionality from simulated behaviour

- Criteria 6–11 were run **against the real OANDA practice API and the real filesystem** on the droplet,
  not a mock provider or an in-memory stub. The mocked unit tests in `test_data_platform.py` exist
  separately, for fast regression coverage on every future code change — they are not cited as the
  evidence for any row in the table above.
- Criterion 8's interruption was a **real process kill** (`timeout 3`), not a simulated exception raised
  inside a test. A mocked-interruption test also exists (`test_interrupted_acquisition_resumes_from_where_it_left_off`)
  for fast regression coverage, again not cited as the primary evidence here.
- S5 (execution-granularity) acquisition is **not** part of `data_platform.py`'s own demonstrated
  capability by design (see `ALPHA_DATA_PLATFORM_ARCHITECTURE.md`'s explicit scope limits) — S5
  functionality was separately, extensively, and repeatedly demonstrated live in this project via
  `OandaPracticeSource` (Phase 0A/0B, WP5A), which remains the correct tool for targeted S5 pulls. This
  report does not claim `data_platform.py` itself handles S5 at platform scale, and no criterion above
  requires it to.

## Unmet criteria

**None of the twelve mandatory criteria are unmet.** Scope limits that are *not* failures, stated
explicitly per the instruction to report these rather than let them pass silently:
- The 90-day pilot (criterion 12) covers H4 only, not the full H1–M1 sweep — justified in
  `ALPHA_PILOT_DATA_VALIDATION_REPORT.md` (H4 is the canonical strategy's own timeframe; finer
  granularities' feasibility was separately established via direct OANDA depth probes in WP5, not
  re-acquired at pilot scale).
- Point-in-time PESTLE/fundamental data inventory (part of WP5's original scope) concluded
  **not available** for historical reconstruction — reported as a limitation, not worked around by
  assuming present-day evidence applies retroactively, per the explicit instruction.