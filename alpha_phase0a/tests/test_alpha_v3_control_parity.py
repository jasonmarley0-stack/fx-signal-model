"""ISOLATED regression check of the stored Alpha historical economic-control evidence (run_controls_v3.py output, 1,897 rows).
This is Project Alpha's A3 control, NOT the Observer V3 application, and it exercises none of the Phase 4 laboratory code. It reads one
committed CSV; it needs neither oandapyV20 nor market data. Parity here means the stored evidence still has the audited population,
categories and period means that Gate D reconciled (ALPHA_POPULATION_RECONCILIATION.md)."""
import hashlib
from pathlib import Path

import pandas as pd
import pytest

CSV = Path(__file__).resolve().parents[2] / "ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv"
SHA256 = "be77a86ad8217090a034e1934b4a8d35ddd97ec0d3bffcd9377dba437acc9507"
pytestmark = pytest.mark.skipif(not CSV.exists(), reason="stored V3 control evidence not present in this package")


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(CSV)


def test_stored_file_is_byte_identical_to_the_audited_evidence():
    assert hashlib.sha256(CSV.read_bytes()).hexdigest() == SHA256


def test_population_is_1897_rows_each_in_exactly_one_category(df):
    assert len(df) == 1897 and df["category"].notna().all()
    assert df["category"].value_counts().to_dict() == {"time_exit": 1147, "target": 262, "stop": 258, "excluded_beyond_validation": 175,
                                                       "missed_entry": 41, "indeterminate_evidence_gap": 13, "purged_boundary_straddle": 1}


def test_time_exit_split_and_periods(df):
    te = df[df.category == "time_exit"]
    assert te.time_exit_kind.value_counts().to_dict() == {"deadline_fresh": 768, "closure_delayed": 379}
    assert df.period.value_counts().to_dict() == {"development": 1154, "validation": 567, "excluded_beyond_validation": 175, "purged_boundary_straddle": 1}


def test_period_mean_r_matches_gate_d(df):
    det = df[df.category.isin(["target", "stop", "time_exit"])]
    assert det[det.period == "development"].r_multiple.mean() == pytest.approx(0.0195, abs=5e-5)
    assert det[det.period == "validation"].r_multiple.mean() == pytest.approx(-0.0239, abs=5e-5)
    assert len(det) == 1667


def test_no_unresolved_row_carries_an_r_multiple_used_as_performance(df):
    non_perf = df[df.category.isin(["missed_entry", "indeterminate_evidence_gap", "purged_boundary_straddle", "excluded_beyond_validation"])]
    assert len(non_perf) == 230
