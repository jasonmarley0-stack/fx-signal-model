# Project Alpha — Phase 3 (Gate D): Evidence Manifest

Supersedes the Phase 2 manifest for everything Phase 3 touched (history on branch `research/alpha-phase0a`).

## Commit chain (branch `research/alpha-phase0a`)

| Commit | Content |
|---|---|
| `ee456c7` | WP15 checkpoint (superseded where noted in `ALPHA_POPULATION_RECONCILIATION.md`) |
| `6ed09e3` | **Freeze** of WP16/WP17/WP18 comparison definitions — before any WP16–18 result existed |
| `2356c6c` | Final economic population V3, drawdown, block-bootstrap ESS, entry sensitivity |
| `b559564` | WP16–WP18 results |
| Gate D commit | Final reports, acceptance, manifest, requirements — hash given in the hand-off message (a manifest cannot contain the hash of its own commit) |

`ALPHA_PHASE3_FROZEN_COMPARISONS.md` and `alpha_phase0a/frozen_phase3.py` are byte-identical at HEAD to their `6ed09e3` versions (`git diff 6ed09e3 HEAD` empty at the time of packaging).

## SHA-256 of deliverables and source

| File | SHA-256 |
|---|---|
| `ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT.md` | `cb25070c20ecb1c802dabde8b79ae0624812b463245a0ac59c59c5c22cb1a8bc` |
| `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv` | `59c657189f21dcafa19b1b7c322e70795dbe1881fe111f6609efd5e163d6eb78` |
| `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv` | `be77a86ad8217090a034e1934b4a8d35ddd97ec0d3bffcd9377dba437acc9507` |
| `ALPHA_POPULATION_RECONCILIATION.md` | `fa946badd863ae337f33f7d96e8e402b1c4099fee01993248e369540543d510b` |
| `ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv` | `2acd99708ac9d59b0e2bf8a0743539d4893ed7ad86986bdc31ea22294578e341` |
| `ALPHA_SIGNAL_EFFECTIVENESS_REPORT.md` | `a67dff2624ae87269e57a1a6c5c90d8d0abd18d8163b7fe7e0a818ce76157f97` |
| `ALPHA_CONDITIONAL_EFFECTIVENESS_RESULTS.csv` | `ee741a1368e497d3976a03e272cf36b383f392ba63f5d8ace3a6de9f7950b509` |
| `ALPHA_INDICATOR_ATTRIBUTION_REPORT.md` | `307b4afcf1353a3e646ba4a86c97da3f5ff965bbcdbd6a3c13db0b5629f44421` |
| `ALPHA_INDICATOR_COMPARISON_RESULTS.csv` | `d148ef58a35d095e7a236683a3e456022ac788430ac5c5c4d6adbfc5009c9d60` |
| `ALPHA_STATISTICAL_UNCERTAINTY_REPORT.md` | `7a1edee5a781d0c6596b0a875a7b85f85ae808664aab7e51c5ffb48b85859a17` |
| `ALPHA_RESEARCH_OPPORTUNITY_REGISTER.md` | `b283736ad4a393aab41a55f48975fecc3b881f2fe6fa431254716f8b5b7bfe8e` |
| `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md` | `044ffc88f6cb581ee1824f6cde05fffab22e3c58559d477621152ea0dd8f9fb0` |
| `ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT_WP15_CHECKPOINT.md` | `27dfd7bd94abc9fdd9aaeee640ff2ade67850ae11c81711dfe0e5f80251f6242` |
| `ALPHA_PHASE3_FROZEN_COMPARISONS.md` | `a53f54d05f789d8cb9e84b683802c66c1a9960492a05e025f04a69af00f2234c` |
| `alpha_phase0a/frozen_phase3.py` | `ac5d4ddde0a74a2abb8ab58a80f16c1a1f8b8ba215f8bc322309d03233a7fef6` |
| `alpha_phase0a/run_controls_v3.py` | `f497ccfbe34dcde095c38429d2a8fcf5723f271fa55eb672286abd0e55d0c685` |
| `alpha_phase0a/signal_returns.py` | `f86870be38de4c8bafe8cbec9d9699d1833ac1b3c49ec1c322b09eddf528aa4b` |
| `alpha_phase0a/block_bootstrap.py` | `04eff6d2fb3b22eb7bda2060926f346dc52ae5e0777f003070db99ec0aeee880` |
| `alpha_phase0a/drawdown.py` | `e917fde2740bb1b190f14a8fa53863fd8782dbbcbf558d5e541f139330558566` |
| `alpha_phase0a/multiple_testing.py` | `a24b770f172640fdff2846385816baadcb6635632f5c048caff7a7288eb03855` |
| `alpha_phase0a/data_platform.py` | `b8264d6ffb3dcb9bf96629e7e7ba1b3009723d1216761fa020f494f44c3d52b9` |
| `alpha_phase0a/wp15_gate_d_baseline.py` | `0263de958eb861b404439538c9244bac4ae15858bec5e45a6c466b48cb5bdfd8` |
| `alpha_phase0a/wp15_entry_convention_check.py` | `0f2ae900f7f58d57d97f0400430026d0156d346664811cd612e3e19e8aae74f8` |
| `alpha_phase0a/wp15_entry_sensitivity_v2.py` | `73768d8c6d67769e3b878a3c861db59c3ce72f0f827882a3de281d8389619713` |
| `alpha_phase0a/wp16_signal_effectiveness.py` | `11eb0f41ec805587f6bdbfb0ede6350d229d05c5b05610ddc1e087d9a6f5a41e` |
| `alpha_phase0a/wp17_conditional_effectiveness.py` | `743417958fe59598e65490ffdbaba773544cef5ceb1c7951d28d09ee7404c9f4` |
| `alpha_phase0a/wp18_indicator_attribution.py` | `02682dcecac8548a1e95f2f743e821bd358c8a97e6262352b73e8b30ea722012` |
| `alpha_phase0a/requirements.txt` | `6d43aff016634228906c4422e9cb85e756dce6f6397d75f1c1eb9253c2a401d3` |
| `alpha_phase0a/REPRODUCE.md` | `e09d5db9ab332dc40bc19f0e2efc676ed15307954cff989268b003a82a320c74` |
| `alpha_phase0a/tests/test_block_bootstrap.py` | `3b76075f90e975db4cc639aef2ba8815c8727939a543b65f140e190be2dda934` |
| `alpha_phase0a/tests/test_drawdown.py` | `b9947bbf2eccb06f82a32e7b2adf884b5c237f815360779f8313235677d49a9a` |
| `alpha_phase0a/tests/test_multiple_testing.py` | `035a37416666feb2cc9178ecad8ae8fd2aee088eb45c0c4f55eb12ac46baed51` |
| `alpha_phase0a/tests/test_signal_returns.py` | `7fd0421f299e4fb8ebea6d94c7090ef318ccbb4b70980a5849e1edebbec4155b` |
| `alpha_phase0a/tests/test_wp18_variants.py` | `a188d2b0ce5e622f897c21838fb0fdc88177ebdb293d5dee5f9c4f4c6c4c15c6` |
| `alpha_phase0a/tests/test_data_platform.py` | `b32e0711a9bd93629f2dbba752c345e8c09ebd1d47087e5ddf30f74f793d234c` |
| `alpha_phase0a/output_gate_d/baseline.json` | `d5c27d986dfb61ab16db0670b0d4f7fb866adeb1987b2e1bf736abbb6d3faa70` |
| `alpha_phase0a/output_gate_d/entry_convention.json` | `baffe5228697a3f352e5c7f7bd4dbf83fe1bf113b3e29fd3319b5670ba8bc31d` |
| `alpha_phase0a/output_gate_d/entry_sensitivity_v2.json` | `64e65fe21167e8bf1f0327e2565c17cadcba572359bf5c5125b48e9a233ea4ed` |
| `alpha_phase0a/output_gate_d/entry_sensitivity_v2_rows.csv` | `46bfd4a0b6a5783f6e235637f651c187cd25b28b03c4ef4ce8cbb68f91fbb851` |
| `alpha_phase0a/output_gate_d/wp16.json` | `a28a2aef5b996c25ba09cbac43423758501ca9e70c39e7bcb09f929f50dd6257` |
| `alpha_phase0a/output_gate_d/wp16_a3_signals.csv` | `82a976175e155d12049cc2857d4ce7e113c2bcc4ab96d2c5ad1825f74ca304db` |
| `alpha_phase0a/output_gate_d/wp17.json` | `a482fc4cc84166d8d8a1f359210e31a06b26ce180dafdc49f5ef2f413fe170d3` |
| `alpha_phase0a/output_gate_d/wp18.json` | `0b21d1c09b77ee77f2f982d2c2af3d5d79dd2f99e5226bc99209be8b52157d59` |

`ALPHA_EVIDENCE_MANIFEST.md` itself is not hashed (self-reference). Preserved earlier evidence (unmodified): `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv` (checkpoint), `ALPHA_CONTROL_{A,B,C}_RESULTS.csv`, `ALPHA_BENCHMARK_RESULTS.md` (superseded by WP16), `alpha_phase0a/run_controls_v2.py`.

## Tests

`.venv/bin/python -m pytest alpha_phase0a/tests -q` → **110 passed**. Environment: Python 3.9.x, numpy 2.0.2, pandas 2.3.3, pyarrow 21.0.0, pytest 8.4.2, oandapyV20 0.7.2 (`alpha_phase0a/requirements.txt`).

## Data

OANDA practice mid-price candles, 7 pairs: H4/H1 2021-12-05 → 2026-12-03; M15/M5/M1 pilot 2026-11-04 → 2026-12-03 (30 days). Stored as partitioned Parquet in `alpha_phase0a/data_platform/parquet/` (24 MB, committed to the repository, manifest `manifest.json`; Phase 2 manifest lists its fingerprints). **The zip does not re-bundle the Parquet data** (it is in git); it bundles code (including the read-only `src/` modules the research code imports), tests, outputs, reports and this evidence; unzip, supply the Parquet from git, and run the tests from the zip root. No data was acquired in Phase 3.

## Reproduction

See `alpha_phase0a/REPRODUCE.md`. Seeds: bootstrap 20261205 (frozen), benchmark 20261204.

## Evidence-status labels

- *Historical development* (2021-12-05 → 2024-12-04): exploratory/discovery data, freely read in all phases.
- *Historical validation* (2024-12-05 → 2026-06-04): out-of-sample for A3's definition only; read for A3 baseline, not for WP17/WP18 selection (no survivors, so not examined for those).
- *Embargo (2026-06-05 → 09-04), known-contaminated (2026-09-05 → 12-04)*: excluded.
- *Prospective untouched* (after the freeze): **not accessed; does not yet exist for any candidate.**

## Unresolved items carried forward

See the numbered limitations in `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md` (entry substitution, 5-day spread sample, Friday availability limit, Control A sample, no prospective data).

## No production, strategy, V2, or V3 changes

Confirmed — see the closing section of `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md`.
