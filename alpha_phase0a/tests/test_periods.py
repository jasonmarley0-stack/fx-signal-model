import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import periods as p


def test_firmly_inside_development_is_development():
    entry = datetime(2022, 6, 1, tzinfo=timezone.utc)
    assert p.classify_period(entry, entry + timedelta(hours=30)) == "development"


def test_firmly_inside_validation_is_validation():
    entry = datetime(2025, 6, 1, tzinfo=timezone.utc)
    assert p.classify_period(entry, entry + timedelta(hours=30)) == "validation"


def test_straddling_dev_validation_boundary_is_purged():
    entry = p.DEVELOPMENT_END - timedelta(hours=10)
    assert p.classify_period(entry, entry + timedelta(hours=30)) == "purged_boundary_straddle"


def test_straddling_validation_embargo_boundary_is_purged():
    entry = p.VALIDATION_END - timedelta(hours=10)
    assert p.classify_period(entry, entry + timedelta(hours=30)) == "purged_boundary_straddle"


def test_entry_at_or_after_validation_end_is_excluded():
    entry = p.VALIDATION_END + timedelta(hours=1)
    assert p.classify_period(entry, entry + timedelta(hours=30)) == "excluded_beyond_validation"


def test_entry_well_before_boundary_with_short_horizon_is_not_purged():
    entry = p.DEVELOPMENT_END - timedelta(hours=40)
    assert p.classify_period(entry, entry + timedelta(hours=30)) == "development"
