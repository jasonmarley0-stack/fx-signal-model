# Project Alpha — Phase 1 (Gate B): Evidence Manifest

Supersedes the Phase 0B manifest for anything this phase touched; prior manifests (Phase 0A, Phase 0B)
are preserved in git history on `research/alpha-phase0a`, not deleted.

## Deliverable file hashes (SHA-256)

| File | SHA-256 |
|---|---|
| `ALPHA_MEASUREMENT_HARDENING_REPORT.md` | `abb60356116cc34ed6642b769d8f1c24c6aa139a6a7ddbee524af632233e0cd8` |
| `ALPHA_MEASUREMENT_ADVERSARIAL_TEST_REPORT.md` | `75535a8a0138a6c1581c74f2478aa6fbf4d4b685fe1231cbf62f202f81855001` |
| `ALPHA_CORRECTED_RECENT_TRADE_FORENSICS_V2.csv` | `d56cf3a6aedb305f7834a5a063a1e33bba4a554fe50868917a165c8af728b6b4` |
| `ALPHA_CANONICAL_STRATEGY_REGISTER.md` (amended) | `54e00a6254be4516984d239f08a89b1e94afb52953e1e0e6c1658107d04758b1` |
| `ALPHA_HISTORICAL_DATA_INVENTORY.csv` | `968f7776dc27c78de3ff632fb5dc5ef8f0a4f2afa4ecfafb5352744cef606ff9` |
| `ALPHA_SPREAD_PROVENANCE_INVESTIGATION.md` | `e86bcc8dd2943015c523123a9a36216a51dc9b6929da66640b7f1b6de74978d4` |
| `ALPHA_STATIC_VS_OBSERVED_SPREAD_ANALYSIS.md` | `127e3816e0c56da32c088f5f44b71edbe2d4d540ae267d51e72d1c845052cc3b` |
| `ALPHA_HISTORICAL_SPREAD_DISTRIBUTIONS.csv` | `6fa85a4df28e71b6eac29825297f6f825c591c9f6c24b753c7392dfff7a29b6b` |
| `ALPHA_DATA_PLATFORM_ARCHITECTURE.md` | `9813801176392c1e581e9ec3eeae4188e6812205ee05c2c2e7575cc198dbd600` |
| `ALPHA_PILOT_DATA_VALIDATION_REPORT.md` | `cba978923721061c6c79d6e3dd58fd34deabd1ef24ae17ce5b34a6e13a512bf4` |
| `ALPHA_FULL_ACQUISITION_RESOURCE_ESTIMATE.md` | `5ac1c6cee0eedb9cf6db8f4fa51854c7653a3b8c4ab264c18ab6b60b91b9ddc0` |
| `ALPHA_RESEARCH_PROTOCOL.md` | `7658f37e3c981805a2e40d8aedb7072aaa2eda6c137165af84bad05994eb206e` |
| `ALPHA_HISTORICAL_CONTROL_SPECIFICATION.md` | `42337de65346108a5888dee2a099fdceced86265a0cc9f86724c8bb832e81cec` |
| `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md` | `d21dc4b21136fdbc5c342e7d03b21a96941a1491f92726c1ea30c74115ccac29` |
| `alpha_phase0a/measurement.py` | `a23887f571731253a8b8f8b4ba5b594f90b688b0ae4f07cb4aee127461f6feb1` |
| `alpha_phase0a/data_platform.py` | `0d67bfb09008e80c9e73f048e85b1c6e17cb8d4480d0fff9abc9ad499bb585c3` |
| `alpha_phase0a/wp5a_spread_research.py` | `df5059f23bd0951d9b3ff3be7a41b5ee8d5b1126b6848beea9fb0aa94bd2d288` |
| `alpha_phase0a/analyze_wp5a_spreads.py` | `3e37961148b29af3903cc3dcafd495dfbe3d92ffa14395358f03ff116c81afda` |
| `alpha_phase0a/compute_hardened_forensics.py` | `34064fb432890aff207a1bfa590b6a3089fed5598ba7225143c9e78f9ed8f1ae` |
| `alpha_phase0a/tests/test_measurement.py` | `43b7cedfdba793f966d2a9e04a11b58a0de107a7eda3c54f27d569d1524a467c` |
| `alpha_phase0a/tests/test_data_platform.py` | `70b853b83472933f74a77674b9907c7faac0b42cce6bc758ce2e894fbbf8671e` |

Phase 0A and 0B's own files are unchanged except where explicitly amended above (`ALPHA_CANONICAL_STRATEGY_REGISTER.md`'s
duplicate-suppression completion, `ALPHA_PHASE0A_SCORING_PROVENANCE.md`'s erratum from the prior gate) —
see those gates' own manifests in git history for their hashes.

## Test results

`pytest alpha_phase0a/tests/ -q` → **52 passed** (4 as-of-candle + 30 measurement + 11 compute_forensics
+ 7 data_platform). `pytest independent_reconstruction/tests/ -q` → **52 passed**, unrelated, unaffected.

## Reproducible commands

```
# WP2A: hardened re-scoring
python3 alpha_phase0a/compute_hardened_forensics.py

# WP5A: spread research (needs OANDA credentials; pulls a live 5-day sample)
python3 alpha_phase0a/wp5a_spread_research.py
python3 alpha_phase0a/analyze_wp5a_spreads.py

# WP6: data platform (needs OANDA credentials)
python3 alpha_phase0a/data_platform.py acquire --pair EURUSD --granularity H4 --start 2026-11-01 --end 2026-11-11
python3 alpha_phase0a/data_platform.py validate --pair EURUSD --granularity H4

# Tests
python3 -m pytest alpha_phase0a/tests/ -q
```

## No production, strategy, V2, or V3 changes

Confirmed throughout: all droplet work used the dedicated scratch directory, read-only against
production files (reused by import or MD5-verified copy); no production file was edited in place; no
scanner/service/timer was started, stopped, or reconfigured; no order was placed; no paid data was
purchased (OANDA practice API only, already approved); no strategy parameter was changed or optimised.
`pyarrow` was installed as a new Python dependency (local venv and droplet venv) — a safe, standard,
open-source library addition for research tooling, not a production or strategy change.

## Unresolved items carried forward, explicitly

- Signal Engine's exact PESTLE-evidence inception date was not pinned down precisely (budget) — WP5's
  conclusion that point-in-time historical PESTLE reconstruction is infeasible does not depend on the
  exact date, so this was not pursued further.
- GBPUSD/AUDUSD/USDCAD/NZDUSD's OANDA historical depth (H1–M1) was not independently re-probed per pair
  the way EURUSD was — generalized from EURUSD's confirmed 5-year depth as a reasonable assumption across
  majors, not independently verified per pair.
- The 3-year/5-year resource estimates for H1–M1 are extrapolated from the measured H4 baseline by
  bar-density ratio, not independently measured at scale.