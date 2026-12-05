"""Project Alpha Phase 4 Stage 0: minimum viable hypothesis research engine (Stage 1 capable).

Rules: strategies are pure functions of a point-in-time view; there is one measurement path; inference is null-centred and dependence-aware;
nothing here executes an alternative hypothesis on real market data (boundaries.real_data_guard). The lab imports neither oandapyV20 nor
data_platform; real-data loading is a separate, guarded tool.
"""
import sys as _sys
from pathlib import Path as _Path

_PARENT = str(_Path(__file__).resolve().parent.parent)
if _PARENT not in _sys.path:          # lets the lab reuse the frozen multiple_testing module without modifying it
    _sys.path.append(_PARENT)
