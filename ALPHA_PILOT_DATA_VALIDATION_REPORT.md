# Project Alpha — Phase 1, WP7: Seven-Pair 90-Day Pilot

Acquired via `alpha_phase0a/data_platform.py` (WP6), H4 granularity (the canonical strategy's own
timeframe per `ALPHA_CANONICAL_STRATEGY_REGISTER.md` — A1/A2/A3 all operate on H4 bars), 2026-09-05
through 2026-12-04, all 7 majors.

## Results

| Metric | Value |
|---|---|
| Pairs | 7 (EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, USDCAD, NZDUSD) |
| Window | 90 calendar days (2026-09-05 → 2026-12-04) |
| Provider requests | 21 (3 chunks × 7 pairs, `CHUNK_DAYS["H4"]=30`) |
| Request errors | **0** |
| Rows acquired | 385 per pair (2,695 total) |
| Duplicate timestamps | **0** per pair (confirmed by `validate_dataset`) |
| Monotonic timestamps | **True** for all 7 pairs |
| Gaps wider than 3 bars | 12 per pair, every single one landing on a Friday-evening-to-Sunday-evening
  boundary (e.g., 2026-09-11T17:00→2026-09-13T21:00, width 187,200s) — correctly identified as weekly
  closures, not flagged as unexplained data loss |
| Total Parquet storage | **416KB** for all 7 pairs, 90 days |
| Retrieval runtime | Well under a minute per pair (3 requests + a 0.5s rate-limit pause each) |
| Bid/ask availability | Not applicable at H4 (mid-only); bid/ask alignment already established
  separately at S5 via `OandaPracticeSource` (WP2/WP3/WP5A) — see note below |

## Data quality

No anomalies beyond the expected weekly closures: no duplicate timestamps, no non-monotonic ordering, no
unexplained gaps at H4 resolution across any of the 7 pairs. This matches the clean behavior already
established for the 14-signal sample's own pre-entry H4 fetches in Phase 0A/0B.

## Execution-evidence (finer-granularity) feasibility — not re-proven, already established

WP7 asks for "sufficiently granular execution data to assess historical measurement feasibility" alongside
the strategy-timeframe data above. This was **not re-acquired as a separate pilot step** because it was
already directly and extensively demonstrated earlier in this project at real scale: WP2's 14-signal S5
bid/ask extraction (183MB, 13/14 clean), WP3's narrow S5 reproduction of the disputed outcome, and WP5A's
5-day/7-pair S5 bid/ask spread sample (54MB, 126 requests, zero errors) all used the same
`OandaPracticeSource` mechanism this platform complements. Re-running an equivalent S5 pull here would
duplicate already-captured evidence rather than add new information, and risks exactly the "indiscriminate
S5 acquisition" the authorization explicitly warns against. `data_platform.py`'s own `CHUNK_DAYS` table
has no S5 entry by design (see `ALPHA_DATA_PLATFORM_ARCHITECTURE.md`) — targeted S5 pulls remain the
existing tool's job, not this platform's.

## Resource estimate basis

This pilot's own measured figures (90 days, 7 pairs, H4) are the basis for
`ALPHA_FULL_ACQUISITION_RESOURCE_ESTIMATE.md`'s 3-year/5-year projections. No multi-year acquisition was
started.