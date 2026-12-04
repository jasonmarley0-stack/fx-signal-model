# Project Alpha — Phase 0B: Evidence Manifest (Gate A)

Supersedes the Phase 0A evidence manifest for anything this phase touched; Phase 0A's own file (now
`ALPHA_EVIDENCE_MANIFEST.md`'s prior content) is preserved in git history, not deleted, consistent with
"do not overwrite Phase 0A results."

## Deliverable file hashes (SHA-256)

| File | SHA-256 |
|---|---|
| `ALPHA_PHASE0B_RESEARCH_INTEGRITY_REPORT.md` | `15763f9d3595fe8979878ca979a2c5921b2fae865322c2578863d204be5abbb5` |
| `ALPHA_CORRECTED_RECENT_TRADE_FORENSICS.csv` | `29b2aa14c750e3d72baeb935a98e4fccfce1d1b84e2d8072a60627c78b1f8d8c` |
| `ALPHA_CORRECTED_MARKET_REGIMES.csv` | `0823e3fe64701390d95b41edf8f656a25fb09101818278e3922f7ef94a6c004b` |
| `ALPHA_FEATURE_LOOKAHEAD_AUDIT.csv` | `9eb684c4fa56740b8be29b0a8dccea91ea71fc12fdbe314f3de4dce89f2c2393` |
| `ALPHA_DISPUTED_OUTCOME_REPORT.md` | `b292e7d7e8419c9b6510530c01f49fbf5a680749560b5a8bb9ff2906e43d6d07` |
| `ALPHA_CANONICAL_STRATEGY_REGISTER.md` | `299e446e8ab5479d1de50c4cb52a63d240b589394e90b5a45ca3faf2fd9c17bf` |
| `ALPHA_BARRIER_PROVENANCE_REPORT.md` | `6932fd8a7f841871b696cba5900cfc2ab74fa5d83898437b5b5bcc160696109e` |
| `ALPHA_SEPTEMBER_BACKTEST_REVIEW.md` | `a37325256f877c6a0365be42a3525893f05f65478738e14bbfc3486c5283f8a3` |
| `ALPHA_PHASE0A_SCORING_PROVENANCE.md` (amended with WP4's erratum) | `a1e32767d5920423e98c164c734513ef7182e4a87cab471623273c319ce00d21` |
| `alpha_phase0a/asof_candles.py` | `1a1a0aa94a326b835ceea1cbf558ca593100ec79c9225bf63611ff460419b2e1` |
| `alpha_phase0a/measurement.py` | `ddb98f449c05d29b9305cbd3e5a9380a0a5976680005f2f09ce0072443315fa3` |
| `alpha_phase0a/compute_corrected_forensics.py` | `234b031d6cd3f3e5aa958dc39f5e0a484696935d63272e77ec0883e0ed894fda` |
| `alpha_phase0a/wp3_disputed_signal2.py` | `659776ab3ffabd56b0f75dbbc669b25d4d50ad1b64a53bf0e5fa9e96557b5e43` |
| `alpha_phase0a/rerun_asof_pre_entry.py` | `1595c785cee862d5bbc662e3bd1ef23406e2c1ec199f10310c9ab92edd5f277a` |
| `alpha_phase0a/recompute_regimes_corrected.py` | `72912c2794c28ee270f6c4f411ad3aa86c551ab9b2ea345c7e67890946330412` |
| `alpha_phase0a/tests/test_asof_candles.py` | `c6127537e8550dffc22cf3c0b8ff73690e661e5a60570a9709735e675f97fba8` |
| `alpha_phase0a/tests/test_measurement.py` | `1fb21b6e318a6f40da33f959db83b2e1776dcef0f2c3d02a13272bfea40c501f` |

Phase 0A's own files (`ALPHA_HISTORICAL_EXTRACTION_REPORT.md`, `ALPHA_RECENT_TRADE_FORENSICS.csv`,
`ALPHA_RECENT_MARKET_REGIMES.csv`, `ALPHA_RESEARCH_HYPOTHESES.md`, the original 14 `alpha_phase0a/output/`
bundles) are unchanged and not re-hashed here — see the Phase 0A manifest in git history
(`research/alpha-phase0a`, commits prior to this phase).

## Test results

`pytest alpha_phase0a/tests/ -q` → **33 passed** (4 as-of-candle tests + 18 measurement-module tests +
11 from Phase 0A, all unaffected by this phase's changes).
`pytest independent_reconstruction/tests/ -q` → **52 passed** (unrelated, confirmed unaffected).

## Reproducible commands

```
# WP1: re-fetch pre-entry bars under the strict as-of-time rule (needs OANDA credentials)
python3 alpha_phase0a/rerun_asof_pre_entry.py performance.json

# WP1: recompute ATR/trend/momentum/regime from the as-of-corrected bars, print before/after
python3 alpha_phase0a/recompute_regimes_corrected.py

# WP2: produce the corrected forensics CSV from measurement.py
python3 alpha_phase0a/compute_corrected_forensics.py

# WP3: reproduce the disputed outcome using production's own unmodified scorer (needs OANDA credentials)
python3 alpha_phase0a/wp3_disputed_signal2.py

# Tests
python3 -m pytest alpha_phase0a/tests/ -q
```

## No production, strategy, V2, or V3 changes

Confirmed throughout: every droplet operation in this phase was read-only against `performance.json`,
`performance_scorer.py`, `src/data/oanda.py`, and `src/spreads.py` (reused by import or MD5-verified
copy, never edited in place); nothing was written to any production path. No scanner, timer, or service
was started, stopped, or reconfigured. `research/alpha-phase0a` is isolated from Codex's V3 development
branch throughout.

## Unresolved items carried forward (explicitly, not silently dropped)

- WP4's register notes `live_scanner.py`'s exact duplicate-suppression mechanism was not independently
  line-traced to the same depth as A1/A2/A4 (budget), flagged as inferred rather than verified.
- A4's spread-floor-dominance (same mechanism as A1-A3, on M30 ATR) was not checked against real
  surviving A4 signal instances — no such records were available in this phase.
- The pre-2026-09-23 genuine-PESTLE contributor's exact host/process (Phase 0A's own WP1B open item) was
  not revisited in this phase; still open.