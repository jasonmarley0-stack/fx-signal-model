# Project Alpha — Phase 2 (Gate C): Evidence Manifest

Supersedes the Phase 1 manifest for anything this phase touched; prior manifests (Phase 0A, 0B, Phase 1)
remain in git history on `research/alpha-phase0a`.

## Deliverable file hashes (SHA-256)

| File | SHA-256 |
|---|---|
| `ALPHA_DATA_PLATFORM_HARDENING_REPORT.md` | `6b7cf88c05a84a2d5ae61029d71515bb402e9a6ca038e04e47b892369b8bb854` |
| `ALPHA_HISTORICAL_DATA_VALIDATION_REPORT.md` | `0b3e448d009781ae57839ec47e59fddf6b0606bbe857c516bc47f64d1827a752` |
| `ALPHA_FROZEN_RESEARCH_PROTOCOL.md` | `d080f8aa1ed77aba0691042eb43a484bc690118a7b460ad8b321b83f68bc78d1` |
| `ALPHA_CANONICAL_REPRODUCTION_REPORT.md` | `7f862169405847a3a6f5360571484ef52917680aa55887944b12e65d06a5842f` |
| `ALPHA_SIGNAL_PARITY_RESULTS.csv` | `d64864f743f9f1ef73bcfa12523d0c48b5073b9b2098f1f3dcb659091bbb3120` |
| `ALPHA_CONTROL_A_RESULTS.csv` | `d4078e22d4c9fffdde3a5b12860463453c9e14a306c30bf77c0ca48bbd571f08` |
| `ALPHA_CONTROL_B_RESULTS.csv` | `19ea0ccf5c486af351c5d7fa909d5ff73731a5d190df24a3a7e11b3234e31d7b` |
| `ALPHA_CONTROL_C_RESULTS.csv` | `667b52a608f59e5580208c43945b649c2924785b65710a55c13103da39011036` |
| `ALPHA_HISTORICAL_PERFORMANCE_REPORT.md` | `fb293935ecaa22518df97bd4f6f7470ed3c658c106f8330e21e4176d43098506` |
| `ALPHA_LEGACY_VS_CORRECTED_RECONCILIATION.md` | `7061c95d0bbc0b5c87ced226191cb214ffe95ae600aa245798a4eb9a9a00deb2` |
| `ALPHA_BENCHMARK_RESULTS.md` | `6765281832e41d3314b8925d1f95d1d635d6cdd487f5d6a157b59dd8d164fa0b` |
| `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md` | `5d50035a98e75cb29b25d2f0afc678bd8d82a88e1ed97af61e17757a552d69ba` |
| `alpha_phase0a/data_platform.py` | `b730a31d00ffe77c78ca5f7d4ceba971ec295623b9cfc77169cdc24b7241f4e5` |
| `alpha_phase0a/canonical_reproduction.py` | `469333c95e2fe0ff4d10af9693d9c7e2829cebf0a5ec477bd78655a4becf0b4f` |
| `alpha_phase0a/wp12_parity_check.py` | `a268a57fa5ab650358062a76ebbdb4238eedfa85707a075cb5af8b385677d9d1` |
| `alpha_phase0a/run_controls.py` | `833a16ea3afd816ee5a6a9286bcb7a61b260d253283757d78e5eaf3ef4c80a18` |
| `alpha_phase0a/run_control_a.py` | `5244a7a2140cce1e1541d3eb64f73b6b528fb5d984e1edd71ddc820893821be4` |
| `alpha_phase0a/run_benchmarks.py` | `447037f8f0e5488366b821810b451acbe272e3aaa99eb9a467ae55c1a1a9b706` |
| `alpha_phase0a/tests/test_data_platform.py` | `fa4190de28e991ab01dd2c268844719fbc6056a2874d56c3d2d29d55bf6d8ee0` |

The 5-year H4/H1 dataset (`alpha_phase0a/data_platform/parquet/`, 24MB, 905+ files) and its manifest
(`manifest.json`, 1,639 entries) are committed directly to git (small enough, per the established
precedent of this phase), not hash-referenced separately — see `research/alpha-phase0a`'s own commit
history for the exact tree.

## Test results

`pytest alpha_phase0a/tests/ -q` → **62 passed** (16 data-platform + 4 as-of-candle + 30 measurement +
11 compute_forensics + 1 cross-module dedup regression). `pytest independent_reconstruction/tests/ -q` →
**52 passed**, unrelated, unaffected.

## Two real bugs found and fixed during this phase, documented in full

1. **`canonical_reproduction.py`'s entry-time field mislabeling** — caught via an impossible 0.0%
   directional accuracy at the 4h horizon. Fixed; full pipeline rerun.
2. **`no_trade` incorrectly counted as a "fired" signal** — caught via an implausible 14.8% win rate at
   a confirmed symmetric 1:1 R:R. Fixed (excluded, matching `performance_scorer.py`'s own documented
   "fired (non-no_trade)" scoring scope); full pipeline rerun, parity reconfirmed 14/14.

Both are detailed in their respective commit messages and in `ALPHA_CANONICAL_REPRODUCTION_REPORT.md` /
`ALPHA_HISTORICAL_PERFORMANCE_REPORT.md`, not hidden or silently corrected.

## Reproducible commands

```
# WP10 (needs OANDA credentials)
python3 alpha_phase0a/data_platform.py acquire --pair EURUSD --granularity H4 --start 2021-12-04 --end 2026-12-04

# WP12
python3 alpha_phase0a/canonical_reproduction.py --start 2021-12-04 --end 2026-12-04 \
  --out alpha_phase0a/output_wp12/reproduced_signals.csv
python3 alpha_phase0a/wp12_parity_check.py

# WP13 (Control A needs OANDA credentials; B/C/benchmarks use already-acquired local data)
python3 alpha_phase0a/run_control_a.py
python3 alpha_phase0a/run_controls.py
python3 alpha_phase0a/run_benchmarks.py

# Tests
python3 -m pytest alpha_phase0a/tests/ -q
```

## No production, strategy, V2, or V3 changes

Confirmed throughout — see `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md`'s own closing section for the full
statement.

## Unresolved items carried forward, explicitly

- Full WP14 breakdown (drawdown, holding duration, pair/session, monthly/annual, correlation-adjusted
  effective sample) not computed — explicit scope limitation, stated in
  `ALPHA_HISTORICAL_PERFORMANCE_REPORT.md` and `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md`.
- Control A's resolved-rate gap vs. Control B (27.0% vs. 31.0%) has a leading hypothesis, not a
  confirmed root cause.
- Control A ran on a 300-signal sample, not the full ~1,722-signal authorised population.