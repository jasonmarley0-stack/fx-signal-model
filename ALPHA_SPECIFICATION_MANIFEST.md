# Project Alpha Phase 4: Specification Manifest (Gate F, specification version 1.1.0)

Branch `research/alpha-phase0a`. Gate E conditional approval + Stage 0 (synthetic fixtures only). **No Phase 4 hypothesis has been executed on real market data; no candidate selected; no parameter changed; no prospective or reserve (R0) data read; no provider request made (A0 blocked: no credentials); no production, V2/V3 or Observer change.**
The Phase 3 manifest (`ALPHA_EVIDENCE_MANIFEST.md`) is unchanged and remains the evidence record for Phases 0-3. Version 1.0.0 specifications (Gate E submission) are retained unmodified as superseded evidence; each 1.1.0 file records the hash of the file it supersedes.

## 1. Versioned, hashed candidate specifications (18 files)

Identifier format `spec_id@version#sha256-prefix(12)`; SHA-256 of the exact file bytes (canonical JSON, enforced by a test). Version 1.1.0 amends conventions only (amendments 1-13, clarifications C-1..C-6); hypotheses, signals, parameters, sensitivities and primary metrics are asserted identical to 1.0.0 by a test. Version 1.1.0 binds Stage 1 only after Gate F acceptance and Gate G authorisation.

| Identifier | File | SHA-256 |
|---|---|---|
| `CSC@1.1.0#ecb98af12d8c` | `alpha_phase0a/phase4_specs/csc_v1.1.0.json` | `ecb98af12d8c0cfaf19b0105c636cdce3f423b70c154fe94aab5426259cc12df` |
| `MR-1@1.1.0#79b23d0e3586` | `alpha_phase0a/phase4_specs/mr1_v1.1.0.json` | `79b23d0e3586f8c5507e6716adadda1b18bd02e581a19ff64c0ea8b8bfcd69f2` |
| `RS-1@1.1.0#6345cca8a145` | `alpha_phase0a/phase4_specs/rs1_v1.1.0.json` | `6345cca8a14558c772482e7ac0ac67340f72c886a044e0f826fd0074c50cd1b5` |
| `SS-1@1.1.0#c1e318952d05` | `alpha_phase0a/phase4_specs/ss1_v1.1.0.json` | `c1e318952d058586b218de2f26287ceeccd9f70e499f261d7eef3b35d8c504d0` |
| `SS-2@1.1.0#677cc0f5bafa` | `alpha_phase0a/phase4_specs/ss2_v1.1.0.json` | `677cc0f5bafa72cf201685a236a617cdca7b6a599d210bafcb8f72baa0a09476` |
| `TC-1@1.1.0#8b0856908177` | `alpha_phase0a/phase4_specs/tc1_v1.1.0.json` | `8b08569081774e6d8f993ccf7768323a69c3486fce63a6e60f8e6435237e013f` |
| `TC-2@1.1.0#d25bd297bd0f` | `alpha_phase0a/phase4_specs/tc2_v1.1.0.json` | `d25bd297bd0fbd73b3de25ff1cabbc11db9ed0d6c5a16054e7dcc828ffba1fa9` |
| `VB-1@1.1.0#2734c3afd0b9` | `alpha_phase0a/phase4_specs/vb1_v1.1.0.json` | `2734c3afd0b91a2a19902f152c7e8236d7045b81bd8dbf720c5c1f9a787b6125` |
| `VB-2@1.1.0#ea1e0c4eb484` | `alpha_phase0a/phase4_specs/vb2_v1.1.0.json` | `ea1e0c4eb4843606df48b031f1076ba82995d8ef7b5f6bb093e9e67d47437a1f` |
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

## 2. Gate F deliverables and Phase 4 documents (SHA-256)

| File | SHA-256 |
|---|---|
| `ALPHA_GATE_E_DECISION_REGISTER.md` | `6c7479fc955df857afe97110ab4713b65b60bc19e2e987aa0ef12e84256bbd22` |
| `ALPHA_STATISTICAL_METHOD_VALIDATION.md` | `93f0e4c270e82d1dc37c9f0ef7ae929034515b2c9d72a80dc4a3b5409d1722d2` |
| `ALPHA_STAGE0_IMPLEMENTATION_REPORT.md` | `bec80867918a3205aa2e03bd921eaa1e75e008e972e72ab98338631d54a55b98` |
| `ALPHA_STAGE0_FUNCTIONAL_ACCEPTANCE_REPORT.md` | `beca2215aec7b5d60db7eba60c1e9e3a5fc1911122c49b9aca7c75ed99e0db0a` |
| `ALPHA_A0_PROVIDER_PROBE_REPORT.md` | `db36d130f6cf3f2a330f7f1897252ae2f893b37f19a73e6e8c5d2f94893b993d` |
| `ALPHA_OBSERVER_INTERFACE_REQUIREMENTS.md` | `32035da2ad09bc32af2989cc5b2ee07239a1d3525933081269c3dfba3ce7f6b6` |
| `ALPHA_STAGE1_EXECUTION_PLAN.md` | `52cc30a883cc244ca26c86b4f6d966adb0b9822e5ba97217c7e28f790b4da63d` |
| `ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md` | `2364c10ea394885df0d08d8a55cfcf40ff4989e2604ee5d0633e06935513f159` |
| `ALPHA_ALTERNATIVE_RESEARCH_PROTOCOL.md` | `77ed01342d360bf972f79055dfa40e8965bbd1fb44507917e1158c97bb64f01f` |
| `ALPHA_ALTERNATIVE_HYPOTHESIS_REGISTER.md` | `32ab6a6000b1da5a7e0a27fd20fbc8810082ced3a2d2185e126edde2d06448c3` |
| `ALPHA_A3_RESEARCH_CLOSEOUT.md` | `89e3bbee97b80f9bfe4dee4d37bf72470732465f52b9b0e6c2346bf61f730675` |
| `ALPHA_EXECUTION_COST_EVIDENCE_PLAN.md` | `873f8dd6aa665070111228513fbead8d52cb75641a57e22ec551cf466e2040da` |
| `ALPHA_RESEARCH_ARCHITECTURE.md` | `5cd6bac7d1329aab5505f229d2ff03d73149fe4ab75022b80831aff725937100` |
| `ALPHA_RESOURCE_AND_DECISION_GATE_PLAN.md` | `ca91ad8fe13d928c4037f693c71eef2f40f9d22ec56a4387d350c0ba25c71dcc` |
| `ALPHA_SPECIFICATION_MANIFEST.md` | not hashed (self-reference) |

`ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md` is generated from the JSON by `python alpha_phase0a/spec_registry.py --render`; a test fails if it drifts.

## 3. Stage 0 source, tools and requirements

| File | SHA-256 |
|---|---|
| `alpha_phase0a/lab/__init__.py` | `e15bdc519f8f261b3f36c5b262c88c0727f55a55a6c422b18643d5786b2cbd66` |
| `alpha_phase0a/lab/benchmarks.py` | `020234773e160b30a6d11b0a29708eaa60628088d3d6d3235e9499726ad1f341` |
| `alpha_phase0a/lab/boundaries.py` | `8f263ea7ec723be1316f4fc8f8a3da8fe57de56d28d1632d898c4dcae4c69f4c` |
| `alpha_phase0a/lab/calendar_ny.py` | `403a5e10f9229162c011faefe38d035026dac29007381868da52eef19e5f72cb` |
| `alpha_phase0a/lab/costs_interface.py` | `a910309af82f493cffa5447ae8d05873fb3946ac91599632a5f23a2574d8414d` |
| `alpha_phase0a/lab/daily.py` | `e506efc477362dcfa132221348f2e970d12b562c11ed634e3aa3816ebf15218a` |
| `alpha_phase0a/lab/evidence.py` | `321abba20aff52ea7ffd585887e50602b088b41c62182c62f3d708e1a351928d` |
| `alpha_phase0a/lab/execution_s1.py` | `51f6f34e6717c922662a0d9975a483a319b1e5d3dcb6238fc33cbb3170476591` |
| `alpha_phase0a/lab/investigate_mr1.py` | `f47e8a59ddc0eacb110fb445733a5e65375cf115cf2158810af7ee55c88a2af5` |
| `alpha_phase0a/lab/pit.py` | `532f8fb7b5d04adb1fa1b6e983fce8709a97ab426ac86063c847697a4f0f4856` |
| `alpha_phase0a/lab/real_data.py` | `f10a4d20ae517927f9adf391fc14338f159c6d1d9a6fd2b83a71054b7c8929b1` |
| `alpha_phase0a/lab/run_stage1_historical.py` | `2c12143e810f311318bb8a9d23e4efa29a00000107b2bdbbef1d9ab2287da0cf` |
| `alpha_phase0a/lab/scan.py` | `44d386fdd17fa8c6ce33d6d1539eda2dc44d59091bae6b8bf8c9977aa0075015` |
| `alpha_phase0a/lab/signals.py` | `85ff00aeb2033174e72d8e7e7e5d5766fa4deaab2568453e5bed44925af3ceb3` |
| `alpha_phase0a/lab/stage1.py` | `0f57af0a437310a81825c14125a9ab22f8aa8fbbad1ac00b193708158700198c` |
| `alpha_phase0a/lab/stage1_export.py` | `9b091f62fb91c26f7ca5562567c6c54421bd0d5157e84ad0f236eeafe1b66896` |
| `alpha_phase0a/lab/stage1_report.py` | `f97765f1be91b9da94220f6056950a0754d32a471cf7c6e69b12315fb42511d9` |
| `alpha_phase0a/lab/stats.py` | `eab8353af39f0d93d9fc7f2615cc94b3e90af856906cf9f3a1f6e4d7656c037a` |
| `alpha_phase0a/lab/strategies.py` | `f7ade07713be1cf45a3f82ba88cae21b734783ec362960472c79ddb796b26d4f` |
| `alpha_phase0a/lab/synthetic.py` | `b92a2b3b37016ef7700c1f41462fb14b469f56100a61684276c913b48177ce71` |
| `alpha_phase0a/lab/validate_pipeline.py` | `5fbbbdc3672a115dc691d676b356aedb096307af5dffc9b771267f1cfbef7b6d` |
| `alpha_phase0a/lab/validate_stats.py` | `fd1ad036a2107667c889110e4382595eb8ce03ebc4d4f612bf4a24c2eaa51b8a` |
| `alpha_phase0a/lab/tools/derive_holiday_calendar.py` | `b77860a346173f8e019c8e41ed0eca8768d11319310ff2e3e740bb07669cb123` |
| `alpha_phase0a/lab/tools/coverage_impact.py` | `223f43f6cf8c42d3f10de293556621f9eb5626b2058e942e93b2f2cabaee798b` |
| `alpha_phase0a/lab/data/holiday_calendar_v1.json` | `3b3ce9287fe2c42609e082f561150ce32b0840e6520e7ef8f678b3fb0e8191d5` |
| `alpha_phase0a/spec_registry.py` | `3ea47e859c87e02f858741c3387db853ad392c20809475e87f6fa6ec24ad3321` |
| `alpha_phase0a/amend_specs_v110.py` | `679198604161904e45f36d7210e4d63022319cd1a3e6b466572c8f063dae4391` |
| `alpha_phase0a/a0_probe.py` | `a709b34772298676c9048752989ca13790fee4425e8dfcdd03873dbcb1c2a048` |
| `alpha_phase0a/build_stage0_package.py` | `83e18b5e6de328e20903179302e193ff48a7daf131cf24701e15fbcb766a2e53` |
| `alpha_phase0a/make_manifest.py` | `0293773b551a321ff077c0d9230aebca352f0c3094e8f69c6711c656fa2535b6` |
| `alpha_phase0a/requirements.txt` | `6d43aff016634228906c4422e9cb85e756dce6f6397d75f1c1eb9253c2a401d3` |
| `alpha_phase0a/REPRODUCE.md` | `6c6d7e7d8eca731740c99339843a4797de2c940807fff93863a07e4350459189` |

## 4. Tests

| File | SHA-256 |
|---|---|
| `alpha_phase0a/tests/conftest.py` | `39bba2ebabef987d0314457ec10cf0a06ca463cc8a161d7dab48e4f1db509a0b` |
| `alpha_phase0a/tests/test_a0_probe.py` | `8b330344385993d533b3399d173a5ef80dd296a999285b158d4ac27e74172ac5` |
| `alpha_phase0a/tests/test_alpha_v3_control_parity.py` | `f750b22d0944550c647e9ad9e086278760468982e758db75989be1c1ec8d05da` |
| `alpha_phase0a/tests/test_lab_benchmarks.py` | `f2aaf1697c0a5f573caf57bd6888d2cfe7e94ad73a34c652ae86bd367a7fd3e7` |
| `alpha_phase0a/tests/test_lab_calendar_daily.py` | `20cbf2a1341fcf537111be1eb926c63d4402988ed8c57e6f19b402be292e2fd5` |
| `alpha_phase0a/tests/test_lab_execution.py` | `c8c657456ee291e9ba7c52ee6d7a806af911719ece0e28193dbf3621f05d7f10` |
| `alpha_phase0a/tests/test_lab_pipeline.py` | `200294dfe2629c1312b3811894a6e37339425b58738a6837623156d0427dc390` |
| `alpha_phase0a/tests/test_lab_stage1_protocol.py` | `3a19b8908807bca68a8e887c599d4884cfb75cb4d1dd398d7c319831077366ed` |
| `alpha_phase0a/tests/test_lab_stage1_report.py` | `784dbda9d7f45ffa1a27ebb16d4b532666d49dc49b41f2cf270fabc543faa2e2` |
| `alpha_phase0a/tests/test_lab_stats.py` | `65261b78dc48542f9da49b43c337e83532bdbb0d01a7d1acf4d3acf9261ad1f5` |
| `alpha_phase0a/tests/test_lab_strategies.py` | `3d3399985adf6070988526a706e599b45ea1b955dabda413a1bb1b7db2d16b3a` |
| `alpha_phase0a/tests/test_phase4_specs.py` | `5621b02d51d25454bcefbb867749f32669f6ee6832a2a0758a6c994a0da24989` |

## 5. Simulation and data-quality results (synthetic, or timestamps/status only)

| File | SHA-256 |
|---|---|
| `alpha_phase0a/lab/results/coverage_impact.json` | `9334ce9386d02995c1b1bc26485de042f8fbff7c66b594d8f001b90ed70a735d` |
| `alpha_phase0a/lab/results/mr1_investigation.json` | `bd2bc9f4e20b8666375a0db3bf390071d05f51bd1b9b7cfa562d8f358477f43a` |
| `alpha_phase0a/lab/results/pipeline_validation.json` | `910879e113aabd39ec213fb01403c15b4ceeffe13f7ad9fdf9c8ed46c5686300` |
| `alpha_phase0a/lab/results/pipeline_validation_mr1_corrected.json` | `3eb49853df4261efc72c04526e3da7e15f3adef93399287a32ed1c96b0c644ad` |
| `alpha_phase0a/lab/results/stage1_prerequisites.json` | `20376dd7a90695996f56c7057a6d694c54d692f15b295b858073c842197cc076` |
| `alpha_phase0a/lab/results/stat_validation.json` | `4fe35cfc8594e6003787da30551cc5dfe0779f9680564069fcd18c451f7c044e` |
| `alpha_phase0a/lab/results/stat_validation_persist.json` | `f4c4cbea8797e68b63e1e1bdff8e594235697a2d60205a08ff7d77651d59db9e` |
| `alpha_phase0a/lab/results/stat_validation_stopping.json` | `50ded642370adf6896a7aea46ccb787f4436688c913fd6da8f395b91aeea842b` |
| `alpha_phase0a/output_stage0/a0_probe_result.json` | `63fbab72d82e2911c7346bd24494ef5219d0a1a5e1bd4392f4692c8e977d8b2a` |

`stat_validation.json` contains a first stopping-study block (target ESS 40) that was degenerate and is superseded by `stat_validation_stopping.json` (target ESS 250).

## 6. Preserved A3 and Phase 3 evidence (unmodified)

| File | SHA-256 |
|---|---|
| `src/combiner.py` | `08efb0360a503c1506a33ba0471c4b15abb9e33c5a6963c9e6f44839809e7df3` |
| `src/spreads.py` | `5198da0fb0d96146b849e606b59c331cd273ef7bdb45084e77152d1eab2872e5` |
| `alpha_phase0a/run_controls_v3.py` | `f497ccfbe34dcde095c38429d2a8fcf5723f271fa55eb672286abd0e55d0c685` |
| `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv` | `be77a86ad8217090a034e1934b4a8d35ddd97ec0d3bffcd9377dba437acc9507` |
| `ALPHA_PHASE3_FROZEN_COMPARISONS.md` | `a53f54d05f789d8cb9e84b683802c66c1a9960492a05e025f04a69af00f2234c` |
| `alpha_phase0a/canonical_reproduction.py` | `469333c95e2fe0ff4d10af9693d9c7e2829cebf0a5ec477bd78655a4becf0b4f` |
| `alpha_phase0a/signal_returns.py` | `f86870be38de4c8bafe8cbec9d9699d1833ac1b3c49ec1c322b09eddf528aa4b` |
| `alpha_phase0a/frozen_phase3.py` | `ac5d4ddde0a74a2abb8ab58a80f16c1a1f8b8ba215f8bc322309d03233a7fef6` |

## 7. Package contents and exclusions
`PROJECT_ALPHA_STAGE0_ACCEPTANCE.zip` is built by `alpha_phase0a/build_stage0_package.py` from the committed tree: the root `ALPHA_*` documents, `alpha_phase0a/` and `src/`. **Excluded:** the stored Parquet market data (`alpha_phase0a/data_platform/parquet/`, about 29 MB), caches, `.venv`, earlier zip packages and unrelated repository files. The two data-quality tools therefore cannot be re-run from the package; their outputs are included. The package's own SHA-256 is reported in the Gate F cover message (an archive cannot contain its own hash).
