# Project Alpha — Phase 0A: Evidence Manifest

## Deliverable file hashes (SHA-256)

| File | SHA-256 |
|---|---|
| `ALPHA_PHASE0A_SCORING_PROVENANCE.md` | `5c4673306357c1a7609185a86b893b88e9e69d0a2e866c8b6b0ccd450956dc2e` |
| `ALPHA_HISTORICAL_EXTRACTION_REPORT.md` | `7dd2d2e2d731b2c962ee55ed44d0033b0fb6998fa323a99c3060c47a7a5fd549` |
| `ALPHA_RECENT_TRADE_FORENSICS.csv` | `0a7844b80374fb22511630ebfbde9aca2886b327044d2c1c18519c2bec6e8b39` |
| `ALPHA_RECENT_MARKET_REGIMES.csv` | `62399f7f6382a4e85eb108b9fcbccf9abda930aa24d72b039d900cf9bec3bd51` |
| `ALPHA_RESEARCH_HYPOTHESES.md` | `1db72c7fca479b476a80a150025d18861ba4bed61a658b2a67b9bda0312962fd` |
| `alpha_phase0a/extract_signal_evidence.py` | `dd756d023fd88a453e7b351e711731cbfb65f60a53b453891fa826fd000d9fef` |
| `alpha_phase0a/compute_forensics.py` | `92201ac00172ec067a469f298ab0559eb08ddd59789c3413a4845e601a9c31e9` |
| `alpha_phase0a/tests/test_compute_forensics.py` | `ce7945f598ec4ec71b08750d6cc9c6d7a15743574a886819d3a60e2e243096f7` |

Raw per-signal extraction bundles (`alpha_phase0a/output/signal_*.json`, 183MB total) are not duplicated
into this manifest's git history — same pattern as the V2 reconstruction work's large evidence exclusions
(see `independent_reconstruction/.gitignore`). Their SHA-256 hashes are in
`ALPHA_HISTORICAL_EXTRACTION_REPORT.md`'s own commit; all 14 are included in the packaged ZIP for this
delivery regardless (see Packaging below), since they are the primary quantitative evidence this phase
produced and are a reasonable size (3.5–17MB each) to ship directly.

## Test results

`pytest alpha_phase0a/tests/ -q` → **11 passed, 0 failed** (new in this phase: ATR calculation, trend
direction/strength, trading-session boundaries, production-outcome corroboration — both the confirming
and non-reproducing cases — same-bar stop/target ambiguity precedence, and the distinction between
"neither barrier reached" vs. "no evidence at all").

`pytest independent_reconstruction/tests/ -q` (pre-existing, unaffected by this phase) → **52 passed, 0
failed**, confirming no regression in the reused `historical_sources.py`.

## Critical data-integrity finding — flagged, not buried

**One of six production-resolved outcomes in the 14-signal sample did not independently reproduce.**
Signal `signal_2.json` (USDJPY, long, logged 2026-11-30T10:00:27Z) is recorded by production's
`performance_scorer.py` as `outcome=target`. Independently re-fetching S5 bid/ask candles for the
identical pair and window and computing the same mid-price check production uses
(`"price":"M"` OHLC), the best mid-price high reached is 160.2920 against a target of 160.3280 — a
0.0360 shortfall that was never closed in this phase's independently-fetched data. The other 5 of 6
resolved outcomes (4 target, 1 stop) were corroborated exactly, several by a wide margin. This is reported
as an open, unresolved discrepancy (possible causes include OANDA practice-environment candle-data
revision between when production scored the trade and when this phase re-fetched it 3 days later, or a
request-window/rounding difference between the M30 and S5 fetches) — not forced to agree with production,
and not treated as proof of a systemic bias given it is 1 of 6, not a majority. See
`ALPHA_RECENT_TRADE_FORENSICS.csv`'s `production_outcome_corroborated` / `corroboration_note` columns for
the full per-signal detail.

## Exact blockers / known limitations

- Signal `signal_13.json` (the most recent of the 14, logged 2026-12-03T14:15:15Z) has an incomplete
  post-entry window: only ~13 of its 30-hour horizon had elapsed at extraction time. Its forensics are
  partial by construction, not an extraction failure (see `ALPHA_HISTORICAL_EXTRACTION_REPORT.md`).
- WP1's own open question (which exact process/host previously wrote genuine-PESTLE records to
  `performance.json` before 2026-09-23, beyond identifying the 3 candidate scripts) was not resolved
  within this phase's time-box and remains open — see `ALPHA_PHASE0A_SCORING_PROVENANCE.md`.
- No independent commercial/third-party historical data provider was used or evaluated in this phase —
  all historical evidence is OANDA practice-environment data, same provider as production (not an
  independent cross-check of OANDA itself).
- Pre-entry trend/momentum/volatility-regime classifications use straightforward, commonly-used
  definitions (ATR, close-vs-N-bars-ago, ATR-percentile rank) chosen for transparency and reproducibility,
  not validated against any external benchmark.

## Reproduction

```
# WP2: re-run extraction for one signal (needs OANDA_API_KEY, OANDA_ENVIRONMENT=practice)
python3 alpha_phase0a/extract_signal_evidence.py --performance-json performance.json --index 0 \
  --out alpha_phase0a/output/signal_0_usdjpy.json

# WP3: recompute forensics/regimes from existing extraction output (no network needed)
python3 alpha_phase0a/compute_forensics.py

# Tests
python3 -m pytest alpha_phase0a/tests/ -q
```

## No production, strategy, or V3 changes

No scanner was restarted, reconfigured, or reactivated. No production code, configuration, V2 evidence,
or V3 development-branch file was modified. All droplet-side work used a dedicated scratch directory
(`/root/alpha_phase0a_scratch/`), read-only against `performance.json` and the droplet's OANDA
credentials. All six production/research services (`prospective-baseline-observer.service`,
`prospective-baseline-observer-v2.service`, `signal-engine.service`, `dashboard-server.service`,
`live-scanner.timer`, and the underlying droplet) were confirmed active/healthy before and after this
phase's work.