# Project Alpha — Stage 1 Evidence Manifest

## 1. Provenance
| Item | Value |
|---|---|
| Branch | `research/alpha-phase0a` |
| Gate F commit (baseline) | `0d8efe5` |
| Commit A — pre-execution corrections, frozen protocol, guard still closed | `bbb0afd` |
| Commit B — guard lift (`real_data_guard()` only) + driver + tests | `515b724` |
| Results commit | the commit that adds this manifest (see `git log`) |
| Data provenance | `STORED_H1_HISTORICAL_SAMPLE_WINDOW_ONLY` |
| Window | [2021-12-05T00:00:00+00:00, 2026-06-05T00:00:00+00:00) |
| Specification version | 1.1.0 |
| Protocol sha256 | `8e161d06a117aaa5865d5c602d376b78b070e1e848237b40e014feea17d3d2f8` |
| Frozen manifest sha256 | `98e35a8ec05dca6a3f670986a7dab4a81d3258b6bb48f12ad6393d7fae886010` (26 artefacts verified at run time) |
| Seeds | primary 20261206; benchmark 20261207 |
| Environment | Python 3.9.6, numpy 2.0.2, pandas 2.3.3 |
| Authorisation token | `GATE-F-CONDITIONAL-ACCEPTANCE-2026-12-06/STAGE1-SINGLE-HISTORICAL-SCREEN` |

## 2. Dataset fingerprints (canonical sha256 over index int64 + OHLC float64 bytes)
| Pair | Rows | First bar (UTC) | Last bar (UTC) | sha256 |
|---|---|---|---|---|
| AUDUSD | 28,000 | 2021-12-05T22:00:00+00:00 | 2026-06-04T23:00:00+00:00 | `b028731715121ec0c58bb706a705b08ea046e148cce116031dd6d91b9a95761e` |
| EURUSD | 28,005 | 2021-12-05T22:00:00+00:00 | 2026-06-04T23:00:00+00:00 | `fbf5ab1939d2cce4c86e2f8e43c78f2d980a51273dbb99fe0220b42762735b0c` |
| GBPUSD | 28,005 | 2021-12-05T22:00:00+00:00 | 2026-06-04T23:00:00+00:00 | `20eb3a357f2f71c20a6364e4dfc8733b58538da34a3d62ff591d6a935bb803be` |
| NZDUSD | 28,009 | 2021-12-05T18:00:00+00:00 | 2026-06-04T23:00:00+00:00 | `601bf650ca886ce946ada072ca2b763e1d849f779d150c9163d2d76e2ac8812f` |
| USDCAD | 28,006 | 2021-12-05T22:00:00+00:00 | 2026-06-04T23:00:00+00:00 | `cfab8e7159b456464c6d5e4106c30226faaa164977e1d2618d759a5c5be0454f` |
| USDCHF | 28,001 | 2021-12-05T22:00:00+00:00 | 2026-06-04T23:00:00+00:00 | `0e0570efdc4ccab5299602e723c663c2409555e4225289829812ee3a595acdcf` |
| USDJPY | 28,005 | 2021-12-05T22:00:00+00:00 | 2026-06-04T23:00:00+00:00 | `150cc3560218cb848eee01bfcdc874b2c39d070a4bc954d45eb73aa753033af0` |

The Parquet files themselves are not in the package. Re-running requires the same local data; the driver recomputes these fingerprints and they must equal the table above.

## 3. Commands
```
# environment
.venv/bin/python -m pytest alpha_phase0a/tests -q            # 307 passed (275 without oandapyV20, 4 modules not collected)
# the single predefined run (refuses a non-empty output directory)
.venv/bin/python -m alpha_phase0a.lab.run_stage1_historical --out alpha_phase0a/output_stage1
# deterministic reproduction and comparison
.venv/bin/python -m alpha_phase0a.lab.run_stage1_historical --out <new empty dir> --reproduce alpha_phase0a/output_stage1      # REPRODUCTION IDENTICAL
# protocol / freeze regeneration (verifies equality; --freeze only before a run)
.venv/bin/python alpha_phase0a/make_stage1_protocol.py
# narrative deliverables from the raw outputs
.venv/bin/python alpha_phase0a/lab/tools/stage1_write_reports.py
```

## 4. Evidence file hashes (sha256)
| File | sha256 |
|---|---|
| ALPHA_STAGE1_PREREQUISITE_ACCEPTANCE.md | `1c2e98ea8c55b8276f4e9f6b83e47a605745c0f325edeb0e67d22c4cba83de21` |
| ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv | `51b808c5a82238da082da8c575ade0d9f9b51d7844c23fe50a9a8bec1c45e211` |
| ALPHA_STAGE1_SIGNAL_AND_BENCHMARK_EVIDENCE.csv | `06523aa837eec16f36233220a7158f5eaefa6d1ded17793b9df9400147227166` |
| ALPHA_STAGE1_STATISTICAL_ANALYSIS.md | `f5fd0c24a72917c4051a0728db4a5c52e6244f5959b565e56f5965914f673908` |
| ALPHA_STAGE1_COMPARATIVE_PERFORMANCE_REPORT.md | `1ffbbcd186523a252ca95224b938c4bbd6fd2ecd74b60d38909a5bed2419288c` |
| ALPHA_STAGE1_RESEARCH_DECISION_REGISTER.md | `f257ad77076ee069cd4cb922091352473006e7668b47bcc7b12cd030b702c298` |
| ALPHA_STAGE1_FUNCTIONAL_ACCEPTANCE_REPORT.md | `8068735800f6a5b6eaf073077adec3409cfccb7a785810d294bbe2c8051717eb` |
| alpha_phase0a/output_stage1/ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv | `51b808c5a82238da082da8c575ade0d9f9b51d7844c23fe50a9a8bec1c45e211` |
| alpha_phase0a/output_stage1/ALPHA_STAGE1_SIGNAL_AND_BENCHMARK_EVIDENCE.csv | `06523aa837eec16f36233220a7158f5eaefa6d1ded17793b9df9400147227166` |
| alpha_phase0a/output_stage1/stage1_results.json | `4db9b48a755428cfee0abf87f40c88a209fc578cac460a6ca76c308c53bdce04` |
| alpha_phase0a/output_stage1/run_manifest.json | `7e14e0a1443a60a33ee91f01416391bbd8440d7d2834097d7d2b5684ae1f2126` |
| alpha_phase0a/lab/stage1_protocol_v1.json | `8e161d06a117aaa5865d5c602d376b78b070e1e848237b40e014feea17d3d2f8` |
| alpha_phase0a/lab/stage1_frozen_v1.json | `98e35a8ec05dca6a3f670986a7dab4a81d3258b6bb48f12ad6393d7fae886010` |
| alpha_phase0a/lab/results/mr1_investigation.json | `bd2bc9f4e20b8666375a0db3bf390071d05f51bd1b9b7cfa562d8f358477f43a` |
| alpha_phase0a/lab/results/pipeline_validation_mr1_corrected.json | `3eb49853df4261efc72c04526e3da7e15f3adef93399287a32ed1c96b0c644ad` |
| alpha_phase0a/lab/results/stage1_prerequisites.json | `20376dd7a90695996f56c7057a6d694c54d692f15b295b858073c842197cc076` |

`PROJECT_ALPHA_STAGE1_RESULTS.zip` cannot contain its own hash; its SHA-256 is reported with the delivery message.

## 5. Contents of the package
Root `ALPHA_*` documents; `alpha_phase0a/` (code, tests, specifications v1.1.0, lab, results, `output_stage1/`, requirements); `src/` (imported by tests). Excluded: Parquet market data, caches, `.venv`, earlier zip packages, `eod_brief.html`, `codex_audit_exports/`, `research/`.

## 6. Access boundaries observed
R0 (2026-06-05..2026-09-04), the excluded period (2026-09-05..2026-12-03) and prospective evidence were not read: the loader pushes the window down as a Parquet row filter, the last bar of every pair is 2026-06-04 23:00 UTC, and the guard refuses any other token or window. No OANDA credentials were searched for or used; the production droplet was not accessed.
