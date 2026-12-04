# Project Alpha — Phase 1, WP6: Historical Data Platform Architecture

**This is a real, operationally demonstrated platform, not architectural documentation in place of
functionality** — every capability below was run live against the real OANDA practice API on the droplet,
not simulated or mocked, before being described here. Mocked unit tests exist separately
(`alpha_phase0a/tests/test_data_platform.py`) for fast, repeatable regression coverage; they are not the
evidence of acceptance — the live runs captured in `ALPHA_PILOT_DATA_VALIDATION_REPORT.md` and this
document are.

## Design

Deliberately lightweight (`alpha_phase0a/data_platform.py`, ~230 lines): a storage and resumability layer
around the existing, already-validated provider access (`src/data/oanda.py`'s `fetch_oanda_candles`),
not a new provider client. No new architectural layer beyond what the acceptance criteria require.

- **Storage**: partitioned Parquet, one file per `(pair, granularity, month)` under
  `alpha_phase0a/data_platform/parquet/{pair}/{granularity}/{YYYY-MM}.parquet`. `pyarrow` was installed
  (previously absent from both the local venv and the droplet venv) specifically to satisfy the stated
  preference for Parquet rather than falling back to a lesser format.
- **Bounded, rate-limit-aware requests**: each acquisition is split into granularity-appropriate chunks
  (`CHUNK_DAYS`: 30d for H4, 15d for H1, 5d for M15, 2d for M5, 1d for M1 — tighter for finer granularities,
  which return proportionally more bars per day), with a `RATE_LIMIT_SLEEP_SECONDS=0.5` pause between live
  requests.
- **Resumability + duplicate detection**: a manifest (`manifest.json`) records every chunk's outcome,
  saved to disk immediately after each chunk (atomic write-then-replace) — not just at the end of a run.
  Before fetching, a chunk is checked against the manifest; an already-`ok` chunk is skipped. This is the
  single mechanism behind both resumability (an interrupted run picks up at the first incomplete chunk)
  and duplicate avoidance (a second call over the same range does no new work and writes no new rows).
- **Content fingerprints**: each successful chunk's fetched DataFrame is hashed
  (`hashlib.sha256(pd.util.hash_pandas_object(df))`) and the hash stored in its manifest entry.
- **Explicit missing-data classification**: a chunk's manifest status is one of `ok`, `no_data`
  (the provider returned zero rows — e.g., a chunk entirely inside a market closure), `error` (a real
  request failure, with the exception message preserved), or `skipped_already_acquired`. `no_data` and
  `error` are never conflated, and neither is ever silently treated as the other.
- **Query**: `query_range(pair, granularity, start, end)` reads the overlapping monthly Parquet files and
  filters to the exact requested window.
- **Validation**: `validate_dataset(pair, granularity)` checks timestamp monotonicity, duplicate
  timestamps, and gaps wider than 3 bars' worth of the granularity's own step size, returning a structured
  report (not a pass/fail boolean) with the specific gap locations.
- **Secure credential handling**: unchanged from the existing, already-approved pattern — `OANDA_API_KEY`
  read once from the environment via `src/data/oanda.py`'s own `_client()`; never logged, never written
  into the manifest, a Parquet file, or any output of this module. Verified directly: the demonstration
  manifest contains no occurrence of "api_key" or "secret" (also asserted by
  `test_manifest_is_reproducible_json`).

## Live functional demonstration (not mocked)

Run directly on the droplet against the real OANDA practice API:

1. **Real retrieval + persistent storage**: `acquire --pair EURUSD --granularity H4 --start 2026-11-01
   --end 2026-11-11` → 1 chunk, `ok`, 43 real H4 bars written to Parquet.
2. **Duplicate acquisition**: the identical call again → `0 ok, 1 skipped_already_acquired` — zero new
   rows written (confirmed via `validate_dataset`: `row_count` unchanged, `duplicate_timestamps: 0`).
3. **Validation**: correctly identified the one real gap in that window (2026-11-06 18:00 → 2026-11-08
   22:00, 187,200s — the expected weekend closure) without being told where to look.
4. **Query**: a specific 2-day sub-range returned exactly the matching real OHLCV rows.
5. **Genuine interrupted acquisition**: a 3-chunk GBPUSD H1 acquisition (45 days) was killed mid-run with
   a real process `timeout` (not a mock) after 2 of 3 chunks completed. Re-running the identical command
   produced `1 ok, 2 skipped_already_acquired` — the two completed chunks were not redone, and the
   previously-interrupted third chunk was fetched successfully. This is a real interruption and a real
   resumption, not a simulated one.

## What this platform does not do (explicit scope limits)

- No market-session/holiday calendar beyond the weekly-closure heuristic already in `measurement.py` —
  WP5's own inventory already flags this as a limitation.
- No point-in-time PESTLE/fundamental storage — WP5 found this isn't retrievable for arbitrary past
  dates in the first place.
- S5 acquisition at platform scale was deliberately not added here — the existing, already-validated
  `OandaPracticeSource` (chunked S5 bid/ask, used throughout Phase 0A/0B/WP5A) remains the tool for
  targeted execution-evidence pulls; this platform's `CHUNK_DAYS` table has no S5 entry, by design, per
  the explicit instruction against indiscriminate S5 acquisition.