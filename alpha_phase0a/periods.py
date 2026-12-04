"""Project Alpha Phase 3 WP15 #8: development/validation period
classification with boundary purging, per ALPHA_FROZEN_RESEARCH_PROTOCOL.md.

Phase 2 only ever excluded the embargo+contaminated window; it never
separated development from validation as two distinct reportable groups,
and never purged a trade whose 30h decision window straddles either
internal boundary -- both fixed here.
"""
from __future__ import annotations

from datetime import datetime, timezone

DEVELOPMENT_START = datetime(2021, 12, 5, tzinfo=timezone.utc)
DEVELOPMENT_END = datetime(2024, 12, 5, tzinfo=timezone.utc)      # exclusive upper bound of development
VALIDATION_END = datetime(2026, 6, 5, tzinfo=timezone.utc)        # exclusive upper bound of validation; embargo begins here


def classify_period(entry_time: datetime, horizon_end: datetime) -> str:
    """Returns exactly one of: 'development', 'validation',
    'purged_boundary_straddle', or 'excluded_beyond_validation'."""
    if entry_time >= VALIDATION_END:
        return "excluded_beyond_validation"
    if entry_time < DEVELOPMENT_END:
        if horizon_end >= DEVELOPMENT_END:
            return "purged_boundary_straddle"
        return "development"
    if horizon_end >= VALIDATION_END:
        return "purged_boundary_straddle"
    return "validation"
