"""Regenerate ALPHA_SPECIFICATION_MANIFEST.md (Gate F, specification version 1.1.0) with SHA-256 of every listed file.

    .venv/bin/python alpha_phase0a/make_manifest.py

Run last, after every listed document is final (the manifest does not hash itself). The specification rows are parsed by
alpha_phase0a/tests/test_phase4_specs.py::test_manifest_hashes_match_files.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SPEC = REPO / "alpha_phase0a" / "phase4_specs"

DELIVERABLES = [
    "ALPHA_GATE_E_DECISION_REGISTER.md", "ALPHA_STATISTICAL_METHOD_VALIDATION.md", "ALPHA_STAGE0_IMPLEMENTATION_REPORT.md",
    "ALPHA_STAGE0_FUNCTIONAL_ACCEPTANCE_REPORT.md", "ALPHA_A0_PROVIDER_PROBE_REPORT.md", "ALPHA_OBSERVER_INTERFACE_REQUIREMENTS.md",
    "ALPHA_STAGE1_EXECUTION_PLAN.md", "ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md", "ALPHA_ALTERNATIVE_RESEARCH_PROTOCOL.md",
    "ALPHA_ALTERNATIVE_HYPOTHESIS_REGISTER.md", "ALPHA_A3_RESEARCH_CLOSEOUT.md", "ALPHA_EXECUTION_COST_EVIDENCE_PLAN.md",
    "ALPHA_RESEARCH_ARCHITECTURE.md", "ALPHA_RESOURCE_AND_DECISION_GATE_PLAN.md",
]
CODE = sorted(str(p.relative_to(REPO)) for p in (REPO / "alpha_phase0a" / "lab").glob("*.py")) + [
    "alpha_phase0a/lab/tools/derive_holiday_calendar.py", "alpha_phase0a/lab/tools/coverage_impact.py", "alpha_phase0a/lab/data/holiday_calendar_v1.json",
    "alpha_phase0a/spec_registry.py", "alpha_phase0a/amend_specs_v110.py", "alpha_phase0a/a0_probe.py", "alpha_phase0a/build_stage0_package.py",
    "alpha_phase0a/make_manifest.py", "alpha_phase0a/requirements.txt", "alpha_phase0a/REPRODUCE.md"]
TESTS = sorted(str(p.relative_to(REPO)) for p in (REPO / "alpha_phase0a" / "tests").glob("*.py") if p.name.startswith(("test_lab_", "test_a0", "test_alpha_v3", "test_phase4", "conftest")))
RESULTS = sorted(str(p.relative_to(REPO)) for p in (REPO / "alpha_phase0a" / "lab" / "results").glob("*.json")) + ["alpha_phase0a/output_stage0/a0_probe_result.json"]
PRESERVED = ["src/combiner.py", "src/spreads.py", "alpha_phase0a/run_controls_v3.py", "ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv", "ALPHA_PHASE3_FROZEN_COMPARISONS.md",
             "alpha_phase0a/canonical_reproduction.py", "alpha_phase0a/signal_returns.py", "alpha_phase0a/frozen_phase3.py"]


def sha(rel: str) -> str:
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def rows(files):
    return "\n".join(f"| `{f}` | `{sha(f)}` |" for f in files)


def main() -> None:
    spec_rows = []
    for ver, note in (("1.1.0", "current (Gate F)"), ("1.0.0", "superseded, retained unmodified")):
        for p in sorted(SPEC.glob(f"*_v{ver}.json")):
            sid = json.loads(p.read_text()).get("id") or "CSC"
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            spec_rows.append(f"| `{sid}@{ver}#{h[:12]}` | `alpha_phase0a/phase4_specs/{p.name}` | `{h}` |")
    # test regex expects: | `<file>` | `<sha>` |  -> put file and hash adjacent (identifier is the first column)
    text = f"""# Project Alpha Phase 4: Specification Manifest (Gate F, specification version 1.1.0)

Branch `research/alpha-phase0a`. Gate E conditional approval + Stage 0 (synthetic fixtures only). **No Phase 4 hypothesis has been executed on real market data; no candidate selected; no parameter changed; no prospective or reserve (R0) data read; no provider request made (A0 blocked: no credentials); no production, V2/V3 or Observer change.**
The Phase 3 manifest (`ALPHA_EVIDENCE_MANIFEST.md`) is unchanged and remains the evidence record for Phases 0-3. Version 1.0.0 specifications (Gate E submission) are retained unmodified as superseded evidence; each 1.1.0 file records the hash of the file it supersedes.

## 1. Versioned, hashed candidate specifications (18 files)

Identifier format `spec_id@version#sha256-prefix(12)`; SHA-256 of the exact file bytes (canonical JSON, enforced by a test). Version 1.1.0 amends conventions only (amendments 1-13, clarifications C-1..C-6); hypotheses, signals, parameters, sensitivities and primary metrics are asserted identical to 1.0.0 by a test. Version 1.1.0 binds Stage 1 only after Gate F acceptance and Gate G authorisation.

| Identifier | File | SHA-256 |
|---|---|---|
{chr(10).join(spec_rows)}

The specification rows above are parsed by `alpha_phase0a/tests/test_phase4_specs.py::test_manifest_hashes_match_files`.

## 2. Gate F deliverables and Phase 4 documents (SHA-256)

| File | SHA-256 |
|---|---|
{rows(DELIVERABLES)}
| `ALPHA_SPECIFICATION_MANIFEST.md` | not hashed (self-reference) |

`ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md` is generated from the JSON by `python alpha_phase0a/spec_registry.py --render`; a test fails if it drifts.

## 3. Stage 0 source, tools and requirements

| File | SHA-256 |
|---|---|
{rows(CODE)}

## 4. Tests

| File | SHA-256 |
|---|---|
{rows(TESTS)}

## 5. Simulation and data-quality results (synthetic, or timestamps/status only)

| File | SHA-256 |
|---|---|
{rows(RESULTS)}

`stat_validation.json` contains a first stopping-study block (target ESS 40) that was degenerate and is superseded by `stat_validation_stopping.json` (target ESS 250).

## 6. Preserved A3 and Phase 3 evidence (unmodified)

| File | SHA-256 |
|---|---|
{rows(PRESERVED)}

## 7. Package contents and exclusions
`PROJECT_ALPHA_STAGE0_ACCEPTANCE.zip` is built by `alpha_phase0a/build_stage0_package.py` from the committed tree: the root `ALPHA_*` documents, `alpha_phase0a/` and `src/`. **Excluded:** the stored Parquet market data (`alpha_phase0a/data_platform/parquet/`, about 29 MB), caches, `.venv`, earlier zip packages and unrelated repository files. The two data-quality tools therefore cannot be re-run from the package; their outputs are included. The package's own SHA-256 is reported in the Gate F cover message (an archive cannot contain its own hash).
"""
    (REPO / "ALPHA_SPECIFICATION_MANIFEST.md").write_text(text)
    print("wrote manifest")


if __name__ == "__main__":
    main()
