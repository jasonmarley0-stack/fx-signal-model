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
    assert len(rows) == len(sr.spec_files()) == 9
    for rel, h in rows.items():
        assert sr.file_sha256(REPO / rel) == h, rel


def test_validate_flags_a_third_hypothesis_in_a_family(specs, common):
    extra = dict(specs[0], id="TC-3")
    problems = sr.validate(specs + [extra], common)
    assert any("max 2" in p for p in problems)
    assert any("budget" in p for p in problems)


def test_validate_flags_missing_field(specs, common):
    broken = dict(specs[0])
    broken.pop("rejection_criteria")
    assert any("rejection_criteria" in p for p in sr.validate([broken] + specs[1:], common))
