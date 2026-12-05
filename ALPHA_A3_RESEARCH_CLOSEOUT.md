# Project Alpha Phase 4 (WP20): Canonical A3 Research Closeout

**Status.** Drafted from management's post-Gate D strategic direction (Option E: discontinue A3 as a candidate for commercial trading; retain A3 as a frozen comparison control). Formal Gate D independent acceptance of `PROJECT_ALPHA_PHASE3.zip` is still pending; this closeout records and preserves the evidence and does not change it. **It does not authorise stopping or modifying any production scanner or observer, and it does not modify, optimise or deploy A3.**

## 1. What is preserved, exactly

| Item | Where | Status |
|---|---|---|
| Canonical A3 configuration (the `live_scanner.py` configuration, identified in Phase 0B) | `ALPHA_CANONICAL_STRATEGY_REGISTER.md`, `alpha_phase0a/canonical_reproduction.py`, `src/combiner.py`, `src/spreads.py`, the strategy modules in `src/strategies/` | Unmodified; hashes in `ALPHA_SPECIFICATION_MANIFEST.md` |
| Historical reproduction and 14/14 signal parity | `ALPHA_CANONICAL_REPRODUCTION_REPORT.md`, `ALPHA_SIGNAL_PARITY_RESULTS.csv` | Unmodified |
| Corrected economic baseline (V3, 1,897 signals) | `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv`, `ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT.md`, `ALPHA_POPULATION_RECONCILIATION.md` | Unmodified |
| Checkpoint baseline (superseded, kept as evidence) | `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv`, `ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT_WP15_CHECKPOINT.md` | Unmodified |
| Benchmarks | WP16 recomputed benchmarks in `ALPHA_SIGNAL_EFFECTIVENESS_REPORT.md` and `ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv`; the Phase 2 benchmark file remains as superseded evidence | Unmodified |
| Research conclusions | WP16-WP19 reports; `ALPHA_FUNCTIONAL_ACCEPTANCE_REPORT.md` | Unmodified |
| Frozen comparison definitions | `ALPHA_PHASE3_FROZEN_COMPARISONS.md`, `alpha_phase0a/frozen_phase3.py` (commit `6ed09e3`) | Byte-identical to the freeze commit |
| Phase 3 package | `PROJECT_ALPHA_PHASE3.zip`, SHA-256 `e67cbad4b22b89dcc8ec4ce24b2b484f910a617e35d78b9bac882b0baf4837a8`; branch commit `c47c1bf` | Unmodified |

## 2. Reasons A3 is discontinued as a commercial candidate (management's five criteria)

| Criterion | Evidence (all historical development / validation; none prospective) |
|---|---|
| Cost-adjusted profit factor below the threshold of 1.30 | Net PF 0.999 (development) and 0.832 (validation) at the observed-p50 spread; gross PF 1.08 and 0.90; static-snapshot cost worse in both periods |
| No demonstrated robust positive expectancy | Gross +0.0195 R (development, 95% interval -0.033 to +0.070) and -0.0239 R (validation, -0.093 to +0.044); net -0.0002 R and -0.0435 R; all intervals span zero under 5-day moving-block bootstrap, with unchanged conclusions across 1-20 day blocks |
| Insufficient effective out-of-sample sample size | Validation variance-ratio ESS about 305 (300-379 across block lengths) against the 500 requirement; roughly 895 trades would be needed |
| No demonstrated directional or return-magnitude advantage | Directional accuracy 47-52% at 4-30 hours with every interval containing 50%; mean 30-hour signed R +0.061 (development) and -0.045 (validation), not distinguishable from zero, from direction-matched random entry or from a naive MA20/50 trend rule (A3 minus D about 0); payoff ratios 0.95-1.13; symmetric favourable and adverse excursions |
| No credible conditional or individual-indicator alternative | WP17: 33 predefined levels, 1 nominal p < 0.05 against 1.65 expected, Holm p >= 0.997, no survivors. WP18: ORB is identically zero on every H4 bar; trend and pattern are each necessary for any signal; no ablation distinguishable from zero or from the full rule; no credible candidate |

Interpretation guard. "Not distinguishable from zero" is not "proven zero": the intervals leave a small true effect (roughly 0.05-0.07 R half-width) unexcluded. The closeout is a management decision on opportunity cost under retained qualification thresholds; it is not a claim of statistical proof that A3 has no edge.

## 3. A3 as a frozen comparison control

* A3's configuration is frozen exactly as above. It is never a candidate, never tuned and never re-parameterised.
* Phase 4 stage reports may include an A3 control column computed through the same executor, window and cost model as the hypothesis under study, using A3's own rules and its V3 population as the reference. This is descriptive context, not a pass/fail comparison.
* The Phase 4 executor must reproduce the 1,897-row V3 economic file exactly under A3's own exit rules before any Phase 4 result is trusted (parity test, `ALPHA_RESEARCH_ARCHITECTURE.md` section 3.3).
* The continuing production observer logs of A3 signals, if management treats them as descriptive control evidence (decision D8), are read-only inputs; reading them changes nothing in production.

## 4. Investigations discontinued

* A3-specific trade-management investigation (Option B of the Phase 3 register): discontinued. With no entry skill and symmetric excursions there is nothing for an exit rule to work on, and searching exit parameters over this sample would be a multiple-comparison trap.
* A3-specific regime or subgroup selection (Option C): discontinued. The frozen WP17 family produced no survivors.
* Weight, threshold or indicator optimisation of A3: discontinued; none was performed in Phases 0-3 and none is authorised.

## 5. Options retained

* **Option D** proceeds as the Phase 4 programme (`ALPHA_ALTERNATIVE_HYPOTHESIS_REGISTER.md`).
* **Option A** (improved signal construction, for example a properly specified opening-range component) is preserved only as a potential future research opportunity, and only as a **genuinely new pre-registered hypothesis**, never as an adjustment to A3. It would require its own hashed specification, a Stage 1-4 path under `ALPHA_ALTERNATIVE_RESEARCH_PROTOCOL.md` and management approval to enter the hypothesis ledger.

## 6. Production isolation

No production scanner, production observer, V2 or V3 (Signal IQ) component was stopped, modified, restarted or reconfigured, and none is authorised to be. The droplet and its services were not accessed. No order was placed and no paid data was purchased.
