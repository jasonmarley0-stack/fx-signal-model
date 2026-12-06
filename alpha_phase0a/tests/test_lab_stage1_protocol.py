"""Frozen Stage 1 protocol, frozen-artefact hashes, cost-scenario provenance and the MR-1 information-window correction."""
import hashlib
import json
import re
from pathlib import Path

import pandas as pd
import pytest

import make_stage1_protocol as mp
import spec_registry as sr
from alpha_phase0a.lab import boundaries as bd, real_data as rd, strategies as st

REPO = Path(__file__).resolve().parents[2]
LAB = REPO / "alpha_phase0a" / "lab"
PROTO = json.loads((LAB / "stage1_protocol_v1.json").read_text())


def test_protocol_file_is_exactly_what_the_generator_writes():
    assert (LAB / "stage1_protocol_v1.json").read_text() == mp.canonical(mp.PROTOCOL)


def test_frozen_manifest_matches_every_frozen_file():
    fr = json.loads((LAB / "stage1_frozen_v1.json").read_text())["sha256"]
    assert set(fr) == set(mp.FROZEN_FILES) and len(fr) >= 25
    assert [f for f, h in fr.items() if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h] == []


def test_window_and_token_are_the_approved_ones():
    w = PROTO["window"]
    assert pd.Timestamp(w["start_utc"]) == bd.APPROVED_START == rd.APPROVED_WINDOW.start
    assert pd.Timestamp(w["end_exclusive_utc"]) == bd.APPROVED_END_EXCLUSIVE == rd.APPROVED_WINDOW.end_exclusive
    assert PROTO["authorisation_token"] == bd.STAGE1_AUTHORISATION
    assert PROTO["run"]["family_size"] == 8 and PROTO["run"]["n_resamples"] == 10000 and PROTO["run"]["primary_seed"] == 20261206 and PROTO["run"]["benchmark_seed"] == 20261207


def test_cost_scenarios_are_complete_finite_and_pip_consistent():
    t = PROTO["cost_scenarios"]["assumed_primary_full_spread"]
    assert set(t) == set(rd.PAIRS)
    for p, v in t.items():
        assert v["pips"] > 0 and v["price_units"] == pytest.approx(v["pips"] * v["pip_size"]) and v["pip_size"] == (0.01 if p == "USDJPY" else 0.0001)
    assert PROTO["cost_scenarios"]["primary_multiple"] == 1.0 and PROTO["cost_scenarios"]["multiples"] == [0.5, 1.0, 2.0]


def test_no_lab_module_reads_spread_evidence_from_the_excluded_period():
    """The 2026-09-11 static snapshot (src/spreads.py) and the 2026-11-29..12-04 S5 sample lie in the excluded period and must not feed Stage 1."""
    for p in LAB.glob("*.py"):
        text = p.read_text()
        assert "ALPHA_HISTORICAL_SPREAD" not in text and not re.search(r"^\s*(from|import)\s+(src\.)?spreads\b", text, re.M), p.name
    assert "NOT used" in PROTO["cost_scenarios"]["provenance"] and "excluded period" in PROTO["cost_scenarios"]["provenance"]


def test_specification_files_used_by_stage1_are_the_unchanged_v110_files():
    man = (REPO / "ALPHA_SPECIFICATION_MANIFEST.md").read_text()
    rows = dict(re.findall(r"\| `(alpha_phase0a/phase4_specs/[^`]+)` \| `([0-9a-f]{64})` \|", man))
    for p in sr.spec_files("1.1.0"):
        assert rows[f"alpha_phase0a/phase4_specs/{p.name}"] == sr.file_sha256(p)
    assert PROTO["specification_version"] == "1.1.0" and PROTO["diagnostic_only"] == []


def test_direction_lookbacks_follow_the_information_window_principle():
    specs = {s["id"]: s for s in sr.load_specs()}
    got = {i: st.direction_lookback_days(s) for i, s in specs.items()}
    assert got == {"TC-1": 20, "TC-2": 60, "MR-1": 60, "VB-1": 21, "VB-2": 1, "RS-1": 0, "SS-1": 0, "SS-2": 0}
    from alpha_phase0a.lab import benchmarks as bm
    assert bm.exclusion_calendar_days(got["MR-1"], 5) == 91 and bm.exclusion_calendar_days(3, 5) == 12      # corrected vs previous MR-1 window


def test_protocol_states_the_single_run_rule_and_stage2_rule():
    assert "One predefined run" in PROTO["run"]["single_run_rule"] and "preserve the original outputs" in PROTO["run"]["single_run_rule"]
    assert "does not justify" in PROTO["stage2_justification_rule"] and "PASS_FRAGILE additionally requires" in PROTO["stage2_justification_rule"]
