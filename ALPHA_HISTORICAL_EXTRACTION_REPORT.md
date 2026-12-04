# Project Alpha — Phase 0A, WP2: Historical Market Data Extraction

## Method

Reused, never rebuilt: `independent_reconstruction/historical_sources.py`'s `OandaPracticeSource`
(validated across the V2 reconstruction phases) for post-entry S5 bid/ask, and `src/data/oanda.py`'s
`fetch_oanda_candles` (the same helper production's `performance_scorer.py` already uses) for pre-entry
trend/volatility bars. New code written for this phase (`alpha_phase0a/extract_signal_evidence.py`) is
only the per-signal orchestration — one bounded request per chunk, one signal per invocation, every
attempt logged individually. No single opaque multi-signal command was used.

- **Pre-entry bars**: H4 mid-price OHLC, 30 days before `logged_at`, one bounded request per signal
  (never more than ~180 bars — well within a single OANDA request).
- **Post-entry bars**: S5 bid/ask, from `logged_at` to `min(logged_at + 30h, now)` — the 30-hour horizon
  **exactly matches** `performance_scorer.py`'s own `MAX_LOOKAHEAD_HOURS`, so this independently re-checks
  production's own measurement window at finer (S5 bid/ask) resolution instead of its M30 mid-price check.
  Each post-entry fetch is split into ≤24,940s chunks (the same cap and safety margin fixed during Phase
  2B), each chunk a separate, individually logged request.

## Signals processed (14 of 14)

Began with one USDJPY signal (2026-11-26T18:17:29Z), validated end-to-end (6/6 requests ok, 133 pre-entry
bars, 31,016 post-entry bars), then expanded sequentially: the remaining 6 USDJPY signals, then the 7
other-pair signals (NZDUSD ×3, USDCHF ×2, EURUSD ×2).

| # | Signal time (UTC) | Pair | Prod. outcome | Requests ok/err | Pre-entry bars | Post-entry bars |
|---|---|---|---|---|---|---|
| 0 | 2026-11-26T18:17:29 | USDJPY | unresolved | 6/0 | 133 | 31,016 |
| 1 | 2026-11-27T14:20:45 | USDJPY | unresolved | 6/0 | 133 | 8,460 |
| 2 | 2026-11-30T10:00:27 | USDJPY | target | 6/0 | 124 | 39,104 |
| 3 | 2026-11-30T10:00:33 | NZDUSD | unresolved | 6/0 | 124 | 33,006 |
| 4 | 2026-12-01T06:00:40 | USDJPY | target | 6/0 | 129 | 40,200 |
| 5 | 2026-12-01T14:00:50 | USDJPY | target | 6/0 | 131 | 40,656 |
| 6 | 2026-12-01T14:00:54 | USDCHF | unresolved | 6/0 | 131 | 34,474 |
| 7 | 2026-12-01T18:00:53 | NZDUSD | unresolved | 6/0 | 132 | 28,582 |
| 8 | 2026-12-02T02:01:52 | USDJPY | target | 6/0 | 133 | 39,892 |
| 9 | 2026-12-02T10:04:32 | USDJPY | stop | 6/0 | 133 | 40,530 |
| 10 | 2026-12-02T10:04:32 | USDCHF | unresolved | 6/0 | 133 | 36,054 |
| 11 | 2026-12-02T14:06:06 | EURUSD | target | 6/0 | 133 | 37,858 |
| 12 | 2026-12-02T14:06:16 | NZDUSD | unresolved | 6/0 | 133 | 32,010 |
| 13 | 2026-12-03T14:15:15 | EURUSD | unresolved | 2/1 | 133 | 8,972 |

**13 of 14 signals: zero errors.** Signal 13 (EURUSD, 2026-12-03T14:15:15Z) is the most recent signal —
only ~13 of its 30-hour post-entry window had elapsed at extraction time (2026-12-04 ~03:36 UTC). Its
first chunk (the ~7 hours that had genuinely occurred) succeeded with 8,972 real candles, preserved; its
second chunk failed with OANDA's own error `"Invalid value specified for 'to'. Time is in the future"` —
a boundary condition from requesting data right up to the live edge of "now," not a data-quality or
transport problem. This signal's window will finish naturally as time passes; it is not re-queried here
per the "bounded, observable" instruction rather than adding retry/backoff machinery for a transient,
self-resolving case.

**Two SSH transport-level disconnections occurred during this work** (connection reset mid-session,
twice) — isolated as transport failures, not retrieval failures: in both cases the remote extraction
process had already completed (or continued running after the local SSH session dropped) and all
requested output files were present and intact on the droplet when reconnected. No data was lost; nothing
was silently treated as synthetic or filled in.

## Provenance

All candle data is OANDA practice-environment S5 bid/ask or H4 mid, fetched live and cached to disk
content-addressed by request parameters (`alpha_phase0a/cache/`, gitignored — same pattern as
`independent_reconstruction/cache*/`). No credentials, account IDs, or purchased/restricted provider data
appear in any output file. SHA-256 of each of the 14 output bundles is recorded in
`ALPHA_EVIDENCE_MANIFEST.md`.

## Limitations

- Post-entry S5 bid/ask candles are OANDA's own historical candle aggregation, not a tick-by-tick
  replay — same caveat as the V2 reconstruction work (discrete samples, not continuous price).
- Signal 13's post-entry window is incomplete by construction (still within its 30h horizon); its
  forensics (WP3) are correspondingly partial and labeled as such.
- No omitted S5 bucket is treated as a synthetic price anywhere in this pipeline — a gap in `candles` is
  a gap, not an interpolated value.