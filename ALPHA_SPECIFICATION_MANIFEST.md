# Project Alpha Phase 4: Specification Manifest (Gate E)

Base: branch `research/alpha-phase0a`, commit `c47c1bf` (Gate D). Specification only: **no Phase 4 hypothesis has been executed on any data; no candidate selected; no parameter optimised; no prospective data read; no data acquired.** The Phase 3 manifest (`ALPHA_EVIDENCE_MANIFEST.md`) is unchanged and remains the evidence record for Phases 0-3.

## 1. Versioned, hashed candidate specifications

Identifier format: `spec_id@version#sha256-prefix(12)`. The SHA-256 is of the exact file bytes (canonical JSON: sorted keys, 2-space indent, trailing newline, enforced by a test). Changing any value requires a new version, a new file name and a new hash; superseded versions stay in the repository. The specifications bind only after Gate E approval.

| Identifier | File | SHA-256 |
|---|---|---|
| `CSC@1.0.0#0034021cdb83` | `alpha_phase0a/phase4_specs/csc_v1.0.0.json` | `0034021cdb838b96aead45a06d6fdb15e8e4249f4ff752afa054c90bae691b4b` |
| `MR-1@1.0.0#e633ab2ad880` | `alpha_phase0a/phase4_specs/mr1_v1.0.0.json` | `e633ab2ad880f6aa1904553ed78dd40ada95cc4be87e5299d0610bad5d9ca99c` |
| `RS-1@1.0.0#9294fd63b022` | `alpha_phase0a/phase4_specs/rs1_v1.0.0.json` | `9294fd63b0225898b1228615adff66d74a7bc66b795423820b976d327d24bbf2` |
| `SS-1@1.0.0#73d3a479ef5c` | `alpha_phase0a/phase4_specs/ss1_v1.0.0.json` | `73d3a479ef5cc3f11f7093e8da2711da654dbe5e3a4fee4025311a624e10ce79` |
| `SS-2@1.0.0#f2782a0643f3` | `alpha_phase0a/phase4_specs/ss2_v1.0.0.json` | `f2782a0643f37868fb15e8309f9c0aa1a8ed31a0399787df6f124cf6b1be15f1` |
| `TC-1@1.0.0#d6519bc9d156` | `alpha_phase0a/phase4_specs/tc1_v1.0.0.json` | `d6519bc9d156748dae4bd5fc579c0f5d8c99f1fabf9d26024c210274e227d9f8` |
| `TC-2@1.0.0#f7732e43d4bf` | `alpha_phase0a/phase4_specs/tc2_v1.0.0.json` | `f7732e43d4bfb917d8f3a226d4667331266ee525ad60fb3306bead29a3bb601b` |
| `VB-1@1.0.0#cb8a51f8050d` | `alpha_phase0a/phase4_specs/vb1_v1.0.0.json` | `cb8a51f8050d36f4b683c7c52c5eeb4a4eed687aba5d3ddda47da69d42c54e99` |
| `VB-2@1.0.0#13388e11d7b7` | `alpha_phase0a/phase4_specs/vb2_v1.0.0.json` | `13388e11d7b74114b07d28737c727989a493eec42309fdf443ec3092eeeb305b` |

The specification rows above are parsed by `alpha_phase0a/tests/test_phase4_specs.py::test_manifest_hashes_match_files`.

## 2. Deliverables (SHA-256)

| File | SHA-256 |
|---|---|
| `ALPHA_A3_RESEARCH_CLOSEOUT.md` | `89e3bbee97b80f9bfe4dee4d37bf72470732465f52b9b0e6c2346bf61f730675` |
| `ALPHA_ALTERNATIVE_HYPOTHESIS_REGISTER.md` | `6665c1fb57e4577956dfb84d4fd6903436b439cc9d886afeb28d0339d04e88f8` |
| `ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md` | `4f0d922031a763439f4c4d4586d90182b0676cf30196b0832bb3c75961a4cfa0` |
| `ALPHA_ALTERNATIVE_RESEARCH_PROTOCOL.md` | `0ef1185ca327f9a90b70429957808ed984f632d78b70d9f4dad97368e99ac047` |
| `ALPHA_EXECUTION_COST_EVIDENCE_PLAN.md` | `873f8dd6aa665070111228513fbead8d52cb75641a57e22ec551cf466e2040da` |
| `ALPHA_RESEARCH_ARCHITECTURE.md` | `5cd6bac7d1329aab5505f229d2ff03d73149fe4ab75022b80831aff725937100` |
| `ALPHA_RESOURCE_AND_DECISION_GATE_PLAN.md` | `ca91ad8fe13d928c4037f693c71eef2f40f9d22ec56a4387d350c0ba25c71dcc` |
| `ALPHA_SPECIFICATION_MANIFEST.md` | not hashed (self-reference) |

`ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md` is generated from the JSON by `python alpha_phase0a/spec_registry.py --render`; a test fails if it drifts from the JSON.

## 3. Tools and outputs added in Phase 4

| File | SHA-256 |
|---|---|
| `alpha_phase0a/spec_registry.py` | `2daa940806749fce5b293d75487be6ffd84d84a21b367703053f63a3f26c1896` |
| `alpha_phase0a/phase4_market_descriptive.py` | `e13131db74f18077910e364dc66cb6431ee2065f58c5c2863ac298012e12ab88` |
| `alpha_phase0a/tests/test_phase4_specs.py` | `85a0bd5401521702fbff3bb25631edc39bd4eb534ac03147b644090b17603148` |
| `alpha_phase0a/output_phase4/cost_to_risk_arithmetic.csv` | `13d446810c756fcab5780080f90ef908b5e5e412f40440c79419a8c7bbc6352c` |

## 4. Preserved A3 and Phase 3 evidence (unmodified, hashed at this commit)

| File | SHA-256 |
|---|---|
| `src/combiner.py` | `08efb0360a503c1506a33ba0471c4b15abb9e33c5a6963c9e6f44839809e7df3` |
| `src/spreads.py` | `5198da0fb0d96146b849e606b59c331cd273ef7bdb45084e77152d1eab2872e5` |
| `alpha_phase0a/canonical_reproduction.py` | `469333c95e2fe0ff4d10af9693d9c7e2829cebf0a5ec477bd78655a4becf0b4f` |
| `alpha_phase0a/run_controls_v3.py` | `f497ccfbe34dcde095c38429d2a8fcf5723f271fa55eb672286abd0e55d0c685` |
| `alpha_phase0a/signal_returns.py` | `f86870be38de4c8bafe8cbec9d9699d1833ac1b3c49ec1c322b09eddf528aa4b` |
| `alpha_phase0a/frozen_phase3.py` | `ac5d4ddde0a74a2abb8ab58a80f16c1a1f8b8ba215f8bc322309d03233a7fef6` |
| `ALPHA_PHASE3_FROZEN_COMPARISONS.md` | `a53f54d05f789d8cb9e84b683802c66c1a9960492a05e025f04a69af00f2234c` |
| `ALPHA_CANONICAL_STRATEGY_REGISTER.md` | `54e00a6254be4516984d239f08a89b1e94afb52953e1e0e6c1658107d04758b1` |
| `ALPHA_CANONICAL_REPRODUCTION_REPORT.md` | `7f862169405847a3a6f5360571484ef52917680aa55887944b12e65d06a5842f` |
| `ALPHA_SIGNAL_PARITY_RESULTS.csv` | `d64864f743f9f1ef73bcfa12523d0c48b5073b9b2098f1f3dcb659091bbb3120` |
| `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv` | `59c657189f21dcafa19b1b7c322e70795dbe1881fe111f6609efd5e163d6eb78` |
| `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv` | `be77a86ad8217090a034e1934b4a8d35ddd97ec0d3bffcd9377dba437acc9507` |
| `ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT.md` | `cb25070c20ecb1c802dabde8b79ae0624812b463245a0ac59c59c5c22cb1a8bc` |
| `ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT_WP15_CHECKPOINT.md` | `27dfd7bd94abc9fdd9aaeee640ff2ade67850ae11c81711dfe0e5f80251f6242` |
| `ALPHA_POPULATION_RECONCILIATION.md` | `fa946badd863ae337f33f7d96e8e402b1c4099fee01993248e369540543d510b` |
| `ALPHA_SIGNAL_EFFECTIVENESS_REPORT.md` | `a67dff2624ae87269e57a1a6c5c90d8d0abd18d8163b7fe7e0a818ce76157f97` |
| `ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv` | `2acd99708ac9d59b0e2bf8a0743539d4893ed7ad86986bdc31ea22294578e341` |
| `ALPHA_CONDITIONAL_EFFECTIVENESS_RESULTS.csv` | `ee741a1368e497d3976a03e272cf36b383f392ba63f5d8ace3a6de9f7950b509` |
| `ALPHA_INDICATOR_ATTRIBUTION_REPORT.md` | `307b4afcf1353a3e646ba4a86c97da3f5ff965bbcdbd6a3c13db0b5629f44421` |
| `ALPHA_INDICATOR_COMPARISON_RESULTS.csv` | `d148ef58a35d095e7a236683a3e456022ac788430ac5c5c4d6adbfc5009c9d60` |
| `ALPHA_STATISTICAL_UNCERTAINTY_REPORT.md` | `7a1edee5a781d0c6596b0a875a7b85f85ae808664aab7e51c5ffb48b85859a17` |
| `ALPHA_RESEARCH_OPPORTUNITY_REGISTER.md` | `b283736ad4a393aab41a55f48975fecc3b881f2fe6fa431254716f8b5b7bfe8e` |
| `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md` | `044ffc88f6cb581ee1824f6cde05fffab22e3c58559d477621152ea0dd8f9fb0` |
| `ALPHA_EVIDENCE_MANIFEST.md` | `0563be173c6ed573c7e4e6565286dc6a057f3bb7089d50e71290bb681a2c13cd` |
| `ALPHA_BENCHMARK_RESULTS.md` | `6765281832e41d3314b8925d1f95d1d635d6cdd487f5d6a157b59dd8d164fa0b` |
| `ALPHA_FROZEN_RESEARCH_PROTOCOL.md` | `d080f8aa1ed77aba0691042eb43a484bc690118a7b460ad8b321b83f68bc78d1` |
| `PROJECT_ALPHA_PHASE3.zip` | `e67cbad4b22b89dcc8ec4ce24b2b484f910a617e35d78b9bac882b0baf4837a8` |

`ALPHA_PHASE3_FROZEN_COMPARISONS.md` and `alpha_phase0a/frozen_phase3.py` are byte-identical to the freeze commit `6ed09e3`.

## 5. Tests and reproduction

```
.venv/bin/python -m pytest alpha_phase0a/tests -q            # Phase 3 suite plus the Phase 4 specification tests
.venv/bin/python alpha_phase0a/spec_registry.py --hashes    # print specification hashes
.venv/bin/python alpha_phase0a/spec_registry.py --render    # regenerate the specifications document
.venv/bin/python alpha_phase0a/phase4_market_descriptive.py # cost-to-risk arithmetic (market-descriptive, no signals)
```

Environment: `alpha_phase0a/requirements.txt` (unchanged from Phase 3).

## 6. Data and evidence status

- Stage 1-3 window: 2021-12-05 to 2026-06-04, research-exposed (all of it). Historical reserve R0: 2026-06-05 to 2026-09-04, unread for any Phase 4 outcome. Excluded: 2026-09-05 to 2026-12-03. Prospective: after each candidate's own freeze instant.
- Specification development used the stored price history only for market-descriptive arithmetic (median ATR14 per pair and its ratio to observed and static spreads), computed over the full stored range 2021-12-05 to 2026-12-03, which includes R0. No signal, return, profit factor or accuracy of any Phase 4 hypothesis was computed.
- No provider request was made in Phase 4. No acquisition is authorised.

## 7. Assumptions and unresolved items

1. **Observer V3** is not defined anywhere in the repository; `ALPHA_RESEARCH_ARCHITECTURE.md` section 4 states the assumption and asks for confirmation (decision D4).
2. **Bid/ask history availability** back to 2021-12-05 is unverified; the A0 probe in the cost plan (14 requests) is the proposed check and needs D2.
3. **Literature references** are listed from memory for orientation and must be verified before any claim relies on them; no performance figure from the literature is used.
4. **Priors** in the hypothesis register are qualitative judgements, not data-derived.
5. **Stage 1-3 numeric rules** are proposals that lock at Gate E (D6); **risk limits L1-L9** are placeholders for management (D5).
6. **Effort, request and storage figures** are estimates, not measurements.
7. The 8-hypothesis Stage 1 family is low-powered for weak effects (see the power table in the register); INCONCLUSIVE_UNDERPOWERED outcomes are expected and are not rescued by relaxing thresholds.
8. Formal Gate D acceptance of `PROJECT_ALPHA_PHASE3.zip` is pending; Phase 4 does not alter any Phase 3 file.

## 8. Not authorised and not done

No backtest of any alternative hypothesis, no candidate selection, no parameter optimisation, no prospective data read, no data acquisition, no production, V2 or V3 (Signal IQ) change, no order placement, no paid data purchase, no strategy deployment. The droplet and production services were not accessed.
