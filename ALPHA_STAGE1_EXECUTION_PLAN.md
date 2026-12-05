# Project Alpha — Stage 1 Execution Plan (Gate F submission; **not authorised to run**)

Execution requires Gate F acceptance **and** an explicit Gate G authorisation. Nothing in this plan has been executed on real data. Stage 0 code is the pipeline described here, validated on synthetic fixtures.

## 1. Preconditions (all must hold before the first real-data command)
1. Gate F acceptance of the Stage 0 package; management confirmation of C-2 and C-6.
2. Gate G authorisation naming the sample window [2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC) (R0 2026-06-05→09-04 and the excluded period 2026-09-05→12-03 stay sealed).
3. A change to `boundaries.real_data_guard()` in a reviewed commit (there is deliberately no runtime flag).
4. Specification hashes recorded: `alpha_phase0a/phase4_specs/*_v1.1.0.json` (see `ALPHA_SPECIFICATION_MANIFEST.md`); the commit that lifts the guard must not change any specification, benchmark, test-statistic or seed.
5. The stored H1 Parquet data present and `validate_dataset` clean for the sample window; holiday calendar `holiday_calendar_v1.json` accepted.

## 2. Procedure (one pass, no iteration on results)
| Step | Action | Output |
|---|---|---|
| S1.0 | Build `MarketData` from stored H1 (sample window only), classify days (COMPLETE / HOLIDAY_* / INVALID), report coverage | `coverage_impact.json` (already produced for the window) |
| S1.1 | For each of the 8 specifications: signals → pair-lock → boundary purge → stop-free fixed-horizon measurement | `signals_<id>.csv` |
| S1.2 | Primary benchmark per spec (E_timing / E_cross_section / E_placebo_window / E_permutation) with seeds fixed in the specification; secondary benchmarks descriptive | benchmark columns |
| S1.3 | Paired differences; null-centred circular moving-block bootstrap at block L; sensitivity lengths; ESS; MC-noise flag | `stage1_summary.json` |
| S1.4 | Holm over the family of 8 (un-run members p = 1); BH reported as descriptive | adjusted p |
| S1.5 | Label each hypothesis: PASS, PASS_FRAGILE, REJECT_NO_EFFECT, REJECT_REVERSE_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED, INCONCLUSIVE_MISSINGNESS | labels |
| S1.6 | Evidence export with manifest, code and specification hashes; deterministic re-run must reproduce byte-identical hashes | `run_manifest.json` |

Run command (once authorised; the loader is the only new code and is wrapped by the guard): `.venv/bin/python -m alpha_phase0a.lab.run_stage1 --spec-version 1.1.0 --out alpha_phase0a/output_stage1` — **this module is intentionally not written in Stage 0**; it is the reviewed change that Gate G would authorise.

## 3. Decision rules (already frozen in the specification)
PASS needs n ≥ 150, ESS ≥ 100, Holm p < 0.05, Δ > 0 and gross mean ≥ break-even cost; outcome and benchmark coverage ≥ 0.95. No parameter, benchmark, block length, seed or threshold may change after the first result. Rejections are final and recorded in the ledger. PASS means "market behaviour is distinguishable from the benchmark", **not** a candidate; Stages 2–4 (cost, robustness, prospective) are separate gates, and the three qualification thresholds are unchanged. At most 2 candidates may be frozen concurrently (D9).

## 4. Known limitations that will apply to Stage 1 results
- ~10–14% of decision days are unavailable for the longer lookbacks because of unexplained or partial-holiday gaps (see decision register §5).
- E_timing, E_permutation and E_placebo_window draw from the same half-year/period as the signals (retrospective); sample is one ~4.5-year window.
- Block-bootstrap validity was established on synthetic dependence structures (size 5–6.6%), with slight over-rejection for persistent direction at n ≈ 75 (see validation report).
- Mid prices only: gross R is a mid-price quantity; cost screening uses scenario spreads until A1/A2.
- Financing proxy ungraded and not point-in-time (decision register §4); Stage 1 does not use it.
- Cross-pair dependence is modelled only via shared calendar-day blocks.
- 8 hypotheses × one benchmark each; Holm controls family-wise error only for that family, not across future hypotheses (the cumulative ledger tracks that).
- None of this exercises Stage 2 interfaces beyond their type definitions.
