# Project Alpha — Phase 2, WP9: Data Platform Hardening

Addresses ten independent-review findings on `data_platform.py` before unrestricted (bounded, 5-year)
historical acquisition. No architectural redesign — every fix is a targeted correction inside the
existing lightweight module.

## Fixes, numbered to the review

1. **Atomic Parquet writes.** `_atomic_write_parquet()` writes to a `.tmp` file in the same directory,
   then `Path.replace()` (atomic on POSIX). Verified by test: a simulated crash during the write (raising
   partway through `to_parquet`) leaves the original file's bytes completely unchanged.
2. **Partition verification before trusting "ok".** `_verify_partition()` reads back the just-written
   month's file immediately after the write and confirms every new row is present with matching values.
   A manifest entry is only `ok` after this passes; otherwise `ok_unverified` — never silently trusted.
   Verified by test: a corrupted file on disk is correctly detected (`_verify_partition` returns `False`),
   not accepted.
3. **Leading/internal/trailing missing observations relative to the requested range.**
   `detect_boundary_gaps()` checks the gap from the requested `start` to the first returned bar and from
   the last bar to the requested `end`, not just gaps between bars that happen to exist. A completely
   empty response is reported as one full leading gap, not silently treated as "no data, nothing else to
   say."
4. **Original timestamp ordering checked before sorting.** `validate_raw_candles()` checks
   `is_monotonic_increasing` on the raw response and records it as an issue if false, *before* the
   eventual `.sort_index()` — an ordering problem is now visible, not silently fixed away.
5. **Identical duplicates vs. conflicting observations.** `_append_to_parquet()` compares OHLC values at
   every overlapping timestamp between new and existing data. Identical values are a true duplicate
   (kept once, as before); differing values are a genuine conflict, logged append-only to
   `conflicts.json` (both the old and new values preserved) — never silently overwritten. The stored
   partition keeps the newly-fetched value, with the conflict explicitly recorded, not hidden.
6. **Explicit candle validation.** `validate_raw_candles()` checks schema (required columns present),
   price validity (positive, non-NaN, high≥low — invalid rows dropped and counted, never stored as-is),
   grid alignment, and the requested date boundary (rows outside `[start, end)` are dropped and counted).
7. **Session-based gap classification, platform-wide.** `validate_dataset()`'s gap detection now calls
   `measurement.is_within_known_weekly_closure()` — the same affirmative-evidence standard already used
   in trade-outcome measurement — rather than classifying by duration alone, which was `data_platform.py`'s
   own remaining gap (measurement.py already did this; the platform's own validator did not, until now).
8. **Fingerprints of the stored dataset, not just the fetch.** Every manifest entry now records both
   `fetched_content_sha256` (the raw provider response, for provenance) and `stored_content_sha256`
   (hashed from the actual merged, on-disk partition after dedup) — the two can legitimately differ
   when a chunk overlaps already-stored data, and conflating them would misrepresent what's actually on
   disk.
9. **Regression tests for all of the above** — see the adversarial test list below.
10. **Provider dependency and credential-free test environment.** `oandapyV20==0.7.2`, confirmed
    installed identically in both the local `.venv` and the droplet's venv via `pip show`. Every test in
    `test_data_platform.py` (16 tests) runs with `fetch_oanda_candles` monkeypatched — none requires real
    credentials, network access, or the droplet; this was already true before this phase and is restated
    here explicitly as the independently reproducible, credential-free test path.

## A real finding caught while hardening, not pre-planned

Point 6's grid-alignment check initially flagged **100% of real EURUSD rows** as misaligned on first live
use — not a bug in the data, but in the check's own assumption: it anchored the expected H4 grid to UTC
midnight (00:00, 04:00, 08:00...), while OANDA's actual H4 bars are anchored to **22:00 UTC** (the FX
trading-day boundary, aligned to the NY 17:00 EST close). Confirmed directly (`first_timestamp_utc:
2026-11-01 22:00:00`) and fixed by re-anchoring the check's reference epoch to 22:00 UTC — after the fix,
a real re-acquisition of the same data reports zero alignment issues, exactly as expected for genuinely
clean data. This is exactly the kind of check this hardening pass was for: it caught a bug in the
*validator*, not just in the data.

## Regression tests

16 tests in `test_data_platform.py` (9 new for WP9, 7 retained from WP6): atomic-write crash safety,
corrupted-partition detection, conflicting vs. identical duplicates, incomplete/invalid candle rows,
missing leading/trailing observations, unsorted provider response detection, and session-aware gap
classification. `pytest alpha_phase0a/tests/ -q` → **61 passed** (full module, including WP1/WP2/WP2A's
existing 45).

## Reproduction

```
python3 alpha_phase0a/data_platform.py acquire --pair EURUSD --granularity H4 --start 2026-11-01 --end 2026-11-11
python3 alpha_phase0a/data_platform.py validate --pair EURUSD --granularity H4
python3 -m pytest alpha_phase0a/tests/test_data_platform.py -q
```