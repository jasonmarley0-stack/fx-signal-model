"""Phase 4 specification-registry tests. These read only specification files; no market data, no strategy execution."""
import json
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import spec_registry as sr  # noqa: E402

REPO = HERE.parent


@pytest.fixture(scope="module")
def specs():
    return sr.load_specs()


@pytest.fixture(scope="module")
def common():
    return sr.load_common()


def test_specification_set_is_well_formed(specs, common):
    assert sr.validate(specs, common) == []


def test_exactly_eight_primary_hypotheses_and_at_most_two_per_family(specs, common):
    assert len(specs) == 8
    assert len(specs) == common["stages"]["stage1"]["primary_comparisons_max"]
    counts = {}
    for s in specs:
        counts[s["family"]] = counts.get(s["family"], 0) + 1
    assert set(counts) == set(sr.FAMILIES)
    assert max(counts.values()) <= sr.MAX_PRIMARY_PER_FAMILY


def test_every_required_field_present_and_nonempty(specs):
    for s in specs:
        for f in sr.REQUIRED_FIELDS:
            assert s.get(f) not in (None, "", [], {}), (s["id"], f)


def test_retained_thresholds_are_not_weakened(common):
    t = common["retained_qualification_thresholds"]
    assert t["cost_adjusted_profit_factor_min"] == 1.30
    assert t["min_effective_out_of_sample_trades"] == 500
    assert "lower bound" in t["net_expectancy"] and "p95" in t["net_expectancy"]
    s4 = common["stages"]["stage4"]
    assert any("500" in x for x in s4["success"]) and any("1.30" in x for x in s4["success"])
    assert s4["max_concurrent_candidates"] == 2


def test_stage2_profit_factor_gate_equals_retained_threshold(common):
    assert any("1.30" in x for x in common["stages"]["stage2"]["pass_all_of"])


def test_files_use_canonical_json_formatting(specs):
    for p in sr.spec_files():
        text = p.read_text()
        assert text == sr.canonical_text(json.loads(text)), p.name


def test_no_horizon_lands_on_a_friday_closure(specs):
    """Daily-family horizons are multiples of 5 trading days so Monday-Thursday entries never plan an exit into the weekend."""
    for s in specs:
        if "horizon_days" in s["parameters"]:
            assert s["parameters"]["horizon_days"] % 5 == 0, s["id"]
            for sens in s["sensitivity"]:
                if sens["parameter"] == "horizon_days":
                    assert all(v % 5 == 0 for v in sens["values"]), s["id"]


def test_sensitivity_includes_primary_value_and_is_one_at_a_time(specs):
    for s in specs:
        for sens in s["sensitivity"]:
            assert s["parameters"][sens["parameter"]] in sens["values"]
        params = [x["parameter"] for x in s["sensitivity"]]
        assert len(params) == len(set(params))


def test_every_spec_discloses_prior_exposure_and_no_outcome(specs):
    for s in specs:
        assert "research-exposed" in s["prior_exposure_disclosure"], s["id"]
        assert "No" in s["prior_exposure_disclosure"], s["id"]


def test_seed_is_distinct_from_earlier_phase_seeds(common):
    assert common["inference"]["seed"] not in (20261204, 20261205)


def test_rendered_markdown_matches_json(specs, common):
    expected = sr.render_markdown(specs, common, sr.current_hashes())
    assert sr.RENDERED.read_text() == expected, "run: python alpha_phase0a/spec_registry.py --render"


def test_manifest_hashes_match_files():
    manifest = (REPO / "ALPHA_SPECIFICATION_MANIFEST.md").read_text()
    rows = dict(re.findall(r"\| `(alpha_phase0a/phase4_specs/[^`]+)` \| `([0-9a-f]{64})` \|", manifest))
    assert len(rows) == len(sr.spec_files()) == 18          # 9 superseded v1.0.0 + 9 current v1.1.0
    for rel, h in rows.items():
        assert sr.file_sha256(REPO / rel) == h, rel


def test_every_spec_file_version_is_present_for_both_versions():
    assert len(sr.spec_files("1.0.0")) == 9 and len(sr.spec_files("1.1.0")) == 9
    assert sr.CURRENT_VERSION == "1.1.0"


def test_v110_changes_no_substantive_hypothesis_parameter_or_signal(specs):
    """Gate E decision D1: amendments are methodological; hypotheses, signals, parameters, sensitivities and primary metrics must be identical."""
    old = {s["id"]: s for s in sr.load_specs("1.0.0")}
    assert set(old) == {s["id"] for s in specs}
    for s in specs:
        o = old[s["id"]]
        for f in ("hypothesis", "signal", "parameters", "sensitivity", "family", "name", "primary_metric"):
            assert s[f] == o[f], (s["id"], f)
        assert s["version"] == "1.1.0" and s["supersedes"]["version"] == "1.0.0"
        assert s["supersedes"]["sha256"] == sr.file_sha256(sr.SPEC_DIR / s["supersedes"]["file"])      # the superseded file is intact


def test_v110_carries_amendment_trail_references_and_feasibility(specs):
    for s in specs:
        assert [a["id"] for a in s["amendments"]] == list(range(1, 14)) + [f"C-{i}" for i in range(1, 7)], s["id"]
        assert s["references_verification"] and s["feasibility"] and s["status_note"], s["id"]


def test_v110_retains_the_three_qualification_thresholds():
    old, new = sr.load_common("1.0.0"), sr.load_common("1.1.0")
    assert new["retained_qualification_thresholds"] == old["retained_qualification_thresholds"]
    assert new["stages"]["stage4"]["max_concurrent_candidates"] == 2


def test_v110_validation_uses_the_extended_required_fields(specs, common):
    for s in specs:
        for f in sr.REQUIRED_FIELDS_V110:
            assert s.get(f) not in (None, "", [], {}), (s["id"], f)
    broken = dict(specs[0])
    broken.pop("amendments")
    assert any("amendments" in p for p in sr.validate([broken] + specs[1:], common))


def test_validate_flags_a_third_hypothesis_in_a_family(specs, common):
    extra = dict(specs[0], id="TC-3")
    problems = sr.validate(specs + [extra], common)
    assert any("max 2" in p for p in problems)
    assert any("budget" in p for p in problems)


def test_validate_flags_missing_field(specs, common):
    broken = dict(specs[0])
    broken.pop("rejection_criteria")
    assert any("rejection_criteria" in p for p in sr.validate([broken] + specs[1:], common))
