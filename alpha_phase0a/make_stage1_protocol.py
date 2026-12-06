"""Write the frozen Stage 1 protocol (lab/stage1_protocol_v1.json) and the frozen-artefact hash list (lab/stage1_frozen_v1.json).

    .venv/bin/python alpha_phase0a/make_stage1_protocol.py [--freeze]

Without --freeze only the protocol is (re)written. With --freeze the hash list of every artefact the real run must not change is written too.
The run driver aborts if any listed file differs from its frozen hash. Run --freeze once, in the commit that precedes the real-data guard change.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LAB = REPO / "alpha_phase0a" / "lab"

PIPS = {"EURUSD": 1.0, "GBPUSD": 1.5, "USDJPY": 1.2, "USDCHF": 1.8, "AUDUSD": 1.5, "USDCAD": 1.8, "NZDUSD": 2.0}
PIP_SIZE = {"USDJPY": 0.01}

PROTOCOL = {
    "id": "STAGE1-PROTOCOL", "version": "1.0.0",
    "authority": "Project Alpha Gate F conditional acceptance and Stage 1 authorisation (management, 2026-12-06)",
    "authorisation_token": "GATE-F-CONDITIONAL-ACCEPTANCE-2026-12-06/STAGE1-SINGLE-HISTORICAL-SCREEN",
    "window": {"start_utc": "2021-12-05T00:00:00+00:00", "end_exclusive_utc": "2026-06-05T00:00:00+00:00",
               "sealed": "R0 (2026-06-05..2026-09-04), the excluded period (2026-09-05..2026-12-03) and all prospective evidence are never read; "
                         "the loader pushes the window down as a Parquet row filter, purging uses decision-to-exit-plus-96h inside the window."},
    "specification_version": "1.1.0",
    "specification_note": "Version 1.1.0 files are unchanged (hashes in ALPHA_SPECIFICATION_MANIFEST.md); this protocol records the Stage 1 methodological corrections beside them. No substantive strategy parameter is altered.",
    "run": {"n_resamples": 10000, "primary_seed": 20261206, "benchmark_seed": 20261207, "family_size": 8, "alpha": 0.05, "n_min": 150, "ess_min": 100.0,
            "coverage_min": 0.95, "benchmark_coverage_min": 0.95,
            "single_run_rule": "One predefined run. Deterministic reproduction of identical inputs is permitted. A crash before any output exists is a defect fix, not a second run. "
                               "A material defect found AFTER results exist: preserve the original outputs and stop for management review."},
    "corrections": [
        {"id": "P1", "title": "MR-1 benchmark information window",
         "text": "E_timing's information-window exclusion (C-6) now uses, for MR-1, the longer of the move lookback and the regime lookback (60 trading days), i.e. 91 calendar days "
                 "instead of 12. Reason: MR-1 conjoins the sign-determining 3-day move with the signed 60-day gate |z60| < 1; given a large 3-day move the gate forces the earlier increments "
                 "of its window to offset it, so pool days in that window carry the signal's direction. Principle: exclude pool days whose forward window overlaps any past increments whose "
                 "realised values condition the sign of the signal. Sign-free gates (ATR/true-range ratios, expansion multiples, sigma normalisers) do not. No other hypothesis has a signed gate longer "
                 "than its direction lookback (checked in ALPHA_STAGE1_PREREQUISITE_ACCEPTANCE.md).",
         "decision_rule_written_before_runs": "adopt only if (a) it follows from the C-6 information-window principle, (b) it leaves the other seven hypotheses unchanged, (c) in every null kind the "
                                              "mean paired difference is within 2.5 standard errors of zero with benchmark coverage >= 0.95; never chosen for favourable performance on any data",
         "evidence": ["alpha_phase0a/lab/results/mr1_investigation.json", "alpha_phase0a/lab/results/pipeline_validation_mr1_corrected.json"],
         "outcome": "ADOPTED. Mean paired difference with 12-day exclusion: -0.020 to -0.022 R (z -5.4 to -5.8, 300 reps x 4 null kinds); with 91-day exclusion: +0.0013 to +0.0043 R (|z| <= 1.2). "
                    "End-to-end MR-1 null rejection rates 3.5-7.0% (were 5.5-10.5%), coverage 1.0. MR-1 is NOT diagnostic-only."},
        {"id": "P2", "title": "Complete finite cost-scenario inputs are mandatory for an economic label",
         "text": "run_stage1 raises MissingCostInputs if any pair that traded lacks a finite positive primary spread scenario; label_hypothesis refuses to label without a finite preliminary cost. "
                 "Nothing is silently bypassed."},
        {"id": "P3", "title": "Missingness reconciliation and scenario wording",
         "text": "Every accepted signal falls in exactly one of: with paired difference, resolved without benchmark, unresolved, missed entry (closure-evidenced), excluded by boundary. "
                 "The missing population is unresolved + resolved-without-benchmark. Sensitivities assign it d = -1R / +1R (SCENARIOS, not bounds) or the observed mean, and report the tipping mean d."},
        {"id": "P4", "title": "Absence of evidence versus evidence of absence; power and MDE",
         "text": "Every hypothesis reports the standard error of the paired mean, the minimum detectable effect at 80% power (unadjusted alpha 0.05 and the Holm strictest level 0.05/8) and the power at the "
                 "preliminary spread cost and at 0.10 R. Label REJECT_NO_EFFECT means only that a positive effect was not established; 'EXCLUDES_EFFECT_ABOVE_COST' is reported only if the upper 95% interval "
                 "end of the paired difference is below the preliminary spread cost per trade; otherwise 'NOT_ESTABLISHED_DOES_NOT_EXCLUDE_EFFECT_ABOVE_COST'. Neither means no edge exists."},
        {"id": "P5", "title": "Dataset, calendar, boundary and hash verification", "text": "lab/tools/stage1_prerequisites.py -> lab/results/stage1_prerequisites.json"},
        {"id": "P6", "title": "No access to R0 or excluded evidence",
         "text": "Loader filter pushdown to the exact window; real_data_guard needs the token and the exact window; cost inputs are an ASSUMED scenario table (below), NOT derived from the 2026-09-11 "
                 "static spread snapshot or the 2026-11-29..12-04 S5 sample, both of which lie in the excluded period."}],
    "cost_scenarios": {
        "provenance": "ASSUMED round-number full spreads (pips) typical of liquid retail-ECN majors, fixed by the analyst before any result. They are scenario inputs, not observed data and not derived from any "
                      "dataset. The 5-day S5 observed sample (2026-11-29..12-04) and src/spreads.py (snapshot 2026-09-11) are in the excluded period and are NOT used.",
        "cost_in_R": "full spread / risk unit D per resolved trade (entry crosses half, exit half), D = 2.0 x ATR14 at entry; spread-only: no slippage, financing, stop gaps or commission",
        "multiples": [0.5, 1.0, 2.0], "primary_multiple": 1.0,
        "assumed_primary_full_spread": {p: {"pips": PIPS[p], "pip_size": PIP_SIZE.get(p, 0.0001), "price_units": round(PIPS[p] * PIP_SIZE.get(p, 0.0001), 8)} for p in PIPS}},
    "financing": "NOT used in Stage 1 (proxy not approved; deferred until a multi-day hypothesis survives).",
    "diagnostic_only": [],
    "classification": "Labels PASS, PASS_FRAGILE, REJECT_NO_EFFECT, REJECT_REVERSE_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED, INCONCLUSIVE_MISSINGNESS exactly as CSC 1.1.0; "
                      "PASS and PASS_FRAGILE are reported separately and neither is approval for commercial trading or candidate nomination.",
    "stage2_justification_rule": "Further Stage 2 expenditure is justified for a hypothesis only if its Stage 1 classification is PASS or PASS_FRAGILE and it is promotable. PASS_FRAGILE additionally requires "
                                 "management review. Any REJECT_* or INCONCLUSIVE_* classification does not justify Stage 2 spending. If no hypothesis qualifies, the report states that the evidence does not justify Stage 2.",
    "no_post_result_changes": "No strategy tuning, parameter search, benchmark amendment or re-run to improve results."}

FROZEN_FILES = [f"alpha_phase0a/lab/{n}.py" for n in ("strategies", "benchmarks", "stats", "daily", "calendar_ny", "pit", "signals", "scan", "execution_s1", "stage1", "stage1_report",
                                                       "stage1_export", "evidence", "real_data")] + [
    "alpha_phase0a/lab/data/holiday_calendar_v1.json", "alpha_phase0a/lab/stage1_protocol_v1.json", "alpha_phase0a/spec_registry.py"] + [
    f"alpha_phase0a/phase4_specs/{p.name}" for p in sorted((REPO / "alpha_phase0a" / "phase4_specs").glob("*_v1.1.0.json"))]


def canonical(o) -> str:
    return json.dumps(o, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze", action="store_true")
    a = ap.parse_args()
    (LAB / "stage1_protocol_v1.json").write_text(canonical(PROTOCOL))
    print("wrote protocol")
    if a.freeze:
        fr = {"purpose": "Hashes of the artefacts the single Stage 1 run must not change. boundaries.py is excluded because the commit that enables the run changes only real_data_guard().",
              "sha256": {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest() for f in FROZEN_FILES}}
        (LAB / "stage1_frozen_v1.json").write_text(canonical(fr))
        print(f"froze {len(fr['sha256'])} files")


if __name__ == "__main__":
    main()
