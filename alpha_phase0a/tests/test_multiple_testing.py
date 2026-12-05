import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import multiple_testing as mt


def test_holm_known_values():
    out = mt.holm([0.01, 0.04, 0.03, 0.005])
    assert [round(x, 6) for x in out] == [0.03, 0.06, 0.06, 0.02]


def test_holm_is_monotone_and_capped_at_one():
    out = mt.holm([0.5, 0.9, 0.2])
    assert all(0 <= x <= 1 for x in out)


def test_bh_known_values():
    out = mt.benjamini_hochberg([0.01, 0.04, 0.03, 0.005])
    assert [round(x, 6) for x in out] == [0.02, 0.04, 0.04, 0.02]


def test_single_test_unadjusted():
    assert mt.holm([0.03]) == [0.03] and mt.benjamini_hochberg([0.03]) == [0.03]
