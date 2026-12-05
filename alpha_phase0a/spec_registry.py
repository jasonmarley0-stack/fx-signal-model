"""Project Alpha Phase 4: loader, validator, hasher and renderer for the versioned pre-registered specifications.

This module reads only the specification files in alpha_phase0a/phase4_specs/. It reads no market data and executes no
strategy: Phase 4 is specification-only until Gate E approval.

    python alpha_phase0a/spec_registry.py --render    # regenerate ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md
    python alpha_phase0a/spec_registry.py --hashes    # print SHA-256 of every specification file
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SPEC_DIR = HERE / "phase4_specs"
RENDERED = REPO / "ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md"

FAMILIES = ("trend_continuation", "mean_reversion", "volatility_compression_breakout", "relative_currency_strength", "session_behaviour")
MAX_PRIMARY_PER_FAMILY = 2

# WP21: every field a hypothesis specification must state, one non-empty entry each.
REQUIRED_FIELDS = (
    "id", "version", "convention", "family", "name", "hypothesis", "rationale_economic", "rationale_statistical",
    "works_when", "fails_when", "data_required", "point_in_time", "parameters", "signal", "timeframe_and_cadence",
    "entry_eligibility", "execution_price", "holding_and_exit", "risk_normalisation", "expected_costs", "primary_metric",
    "primary_benchmark", "secondary_benchmark", "statistics", "minimum_sample", "rejection_criteria", "sensitivity",
    "prior_exposure_disclosure", "references", "references_note",
)


def canonical_text(obj: dict) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def spec_files() -> list[Path]:
    return sorted(SPEC_DIR.glob("*_v*.json"))


def load_common() -> dict:
    return json.loads((SPEC_DIR / "csc_v1.0.0.json").read_text())


def load_specs() -> list[dict]:
    out = []
    for p in spec_files():
        if p.name.startswith("csc_"):
            continue
        out.append(json.loads(p.read_text()))
    return sorted(out, key=lambda s: (FAMILIES.index(s["family"]), s["id"]))


def validate(specs: list[dict], common: dict) -> list[str]:
    """Return a list of problems (empty if the specification set is well-formed)."""
    problems: list[str] = []
    ids = [s.get("id") for s in specs]
    if len(set(ids)) != len(ids):
        problems.append("duplicate hypothesis ids")
    per_family: dict[str, int] = {}
    for s in specs:
        for f in REQUIRED_FIELDS:
            v = s.get(f)
            if v in (None, "", [], {}):
                problems.append(f"{s.get('id')}: missing or empty field {f}")
        if s.get("family") not in FAMILIES:
            problems.append(f"{s.get('id')}: unknown family {s.get('family')}")
        per_family[s.get("family")] = per_family.get(s.get("family"), 0) + 1
        conv = s.get("convention", {})
        if conv.get("id") != common["convention_id"] or conv.get("version") != common["version"]:
            problems.append(f"{s.get('id')}: convention reference does not match CSC {common['version']}")
        for sens in s.get("sensitivity", []):
            if sens["parameter"] not in s.get("parameters", {}):
                problems.append(f"{s.get('id')}: sensitivity parameter {sens['parameter']} is not a declared parameter")
            elif s["parameters"][sens["parameter"]] not in sens["values"]:
                problems.append(f"{s.get('id')}: sensitivity values for {sens['parameter']} must include the primary value")
    for fam, n in per_family.items():
        if n > MAX_PRIMARY_PER_FAMILY:
            problems.append(f"family {fam} has {n} primary hypotheses (max {MAX_PRIMARY_PER_FAMILY})")
    if len(specs) > common["stages"]["stage1"]["primary_comparisons_max"]:
        problems.append("more hypotheses than the Stage 1 primary-comparison budget")
    return problems


def _md_list(items) -> str:
    return "\n".join(f"- {i}" for i in items)


def render_markdown(specs: list[dict], common: dict, hashes: dict[str, str]) -> str:
    out = ["# Project Alpha Phase 4: Pre-registered Strategy Specifications (Gate E submission)", ""]
    out.append("**Specification only.** No Phase 4 hypothesis has been backtested, inspected on historical data, optimised or run on prospective data. "
               "Every value below is a conventional unit stated with its rationale. This document is generated from the hashed JSON files in "
               "`alpha_phase0a/phase4_specs/` by `alpha_phase0a/spec_registry.py --render`; the JSON files are the normative source and their SHA-256 values are in "
               "`ALPHA_SPECIFICATION_MANIFEST.md`. The specifications bind only after Gate E approval; any later change requires a new version and a new hash.")
    out += ["", "## Index", "", "| ID | Family | Name | Primary horizon / window | File SHA-256 (first 16) |", "|---|---|---|---|---|"]
    for s in specs:
        fn = f"{s['id'].lower().replace('-', '')}_v{s['version']}.json"
        hz = s["parameters"].get("horizon_days")
        hz = f"{hz} trading days" if hz else (f"{s['parameters'].get('hold_hours')} hours")
        out.append(f"| {s['id']} | {s['family']} | {s['name']} | {hz} | `{hashes.get(fn, '')[:16]}` |")
    out += ["", f"Shared conventions: `csc_v{common['version']}.json` (SHA-256 `{hashes.get('csc_v' + common['version'] + '.json', '')}`). "
            "Every hypothesis below inherits the CSC exactly as written there; section 0 summarises the CSC for the reader's convenience; the JSON file is normative.", ""]
    out += ["## 0. Common Specification Conventions (CSC) summary", ""]
    for key in ("clocks", "indicators", "state_and_fresh_signals", "entry", "exit", "position_rules", "risk_normalisation", "costs", "inference", "benchmarks"):
        out += [f"### CSC: {key}", ""]
        for k, v in common[key].items():
            if isinstance(v, list):
                out.append(f"- **{k}**: " + "; ".join(str(x) for x in v))
            elif isinstance(v, dict):
                out.append(f"- **{k}**: " + "; ".join(f"{a} = {b}" for a, b in v.items()))
            else:
                out.append(f"- **{k}**: {v}")
        out.append("")
    out += ["### CSC: stage gates (normative text is in `ALPHA_ALTERNATIVE_RESEARCH_PROTOCOL.md`)", ""]
    for st, body in common["stages"].items():
        out.append(f"- **{st}** ({body['name']}): " + "; ".join(f"{k}: {v}" for k, v in body.items() if k != "name"))
    out += ["", "### CSC: retained qualification thresholds", ""]
    for k, v in common["retained_qualification_thresholds"].items():
        out.append(f"- **{k}**: {v}")
    out.append("")
    for s in specs:
        out += [f"## {s['id']}: {s['name']}", "", f"*Family:* {s['family']}  |  *Version:* {s['version']}  |  *Convention:* CSC {s['convention']['version']}", "",
                f"**Hypothesised behaviour.** {s['hypothesis']}", "",
                f"**Economic rationale.** {s['rationale_economic']}", "",
                f"**Statistical rationale.** {s['rationale_statistical']}", "",
                f"**Expected to work when.** {s['works_when']}", "", f"**Expected to fail when.** {s['fails_when']}", "",
                f"**Required data.** {s['data_required']}", "", f"**Point-in-time availability.** {s['point_in_time']}", "",
                "**Parameters (fixed before any data is examined).** " + ", ".join(f"`{k}` = {v}" for k, v in s["parameters"].items()), "",
                "**Signal construction.**", "", _md_list(s["signal"]), "",
                f"**Timeframe and cadence.** {s['timeframe_and_cadence']}", "", f"**Entry eligibility.** {s['entry_eligibility']}", "",
                f"**Executable price convention.** {s['execution_price']}", "", f"**Holding period and exit.** {s['holding_and_exit']}", "",
                f"**Position-risk normalisation.** {s['risk_normalisation']}", "", f"**Expected transaction costs.** {s['expected_costs']}", "",
                f"**Primary performance metric.** {s['primary_metric']}", "", f"**Primary comparison benchmark.** {s['primary_benchmark']}", "",
                f"**Secondary (descriptive) benchmark.** {s['secondary_benchmark']}", "", f"**Statistical testing and uncertainty.** {s['statistics']}", "",
                f"**Minimum sample requirements.** {s['minimum_sample']}", "", f"**Explicit rejection criteria.** {s['rejection_criteria']}", "",
                "**Predetermined parameter sensitivity (one-at-a-time; reported only, never used for selection).** "
                + "; ".join(f"`{x['parameter']}` in {x['values']}" for x in s["sensitivity"]), "",
                f"**Prior exposure disclosure.** {s['prior_exposure_disclosure']}", "",
                "**References** (" + s["references_note"] + "): " + "; ".join(s["references"]), ""]
    return "\n".join(out) + "\n"


def current_hashes() -> dict[str, str]:
    return {p.name: file_sha256(p) for p in spec_files()}


def main(argv: list[str]) -> int:
    specs, common = load_specs(), load_common()
    problems = validate(specs, common)
    if problems:
        print("\n".join(problems))
        return 1
    if "--hashes" in argv:
        for n, h in current_hashes().items():
            print(f"{h}  {n}")
    if "--render" in argv:
        RENDERED.write_text(render_markdown(specs, common, current_hashes()))
        print(f"wrote {RENDERED.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
