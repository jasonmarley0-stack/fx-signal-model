"""Test-environment handling (Gate F). The Phase 0-3 data-platform tests need the optional `oandapyV20` package (data ACQUISITION only);
the Stage 0 lab tests do not. When oandapyV20 is not installed, test modules that depend on it (directly or transitively) are NOT collected,
and the pytest header and summary state exactly which modules were skipped, so a missing optional dependency is explicit, never silent."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ALPHA = Path(__file__).resolve().parent.parent
REPO = ALPHA.parent
for p in (str(REPO), str(ALPHA), str(REPO / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

try:                                   # a real import, not find_spec: a broken or stubbed package must count as unavailable
    import oandapyV20  # noqa: F401
    OANDA_AVAILABLE = True
except ImportError:
    OANDA_AVAILABLE = False


def _importers_of_oanda() -> set:
    """Modules in alpha_phase0a (by file stem) that import oandapyV20 or, transitively, a module that does, at MODULE level (column 0).
    A lazy import inside a function (e.g. a0_probe._real_fetch) does not make the module unusable without the package."""
    srcs = {p.stem: p.read_text(errors="ignore") for p in ALPHA.glob("*.py")}
    for p in (REPO / "src").rglob("*.py"):                          # e.g. src/data/oanda.py -> "data.oanda"
        srcs[".".join(p.relative_to(REPO / "src").with_suffix("").parts)] = p.read_text(errors="ignore")
    need = {k for k, v in srcs.items() if re.search(r"^(import|from)\s+oandapyV20", v, re.M)}
    changed = True
    while changed:
        changed = False
        for k, v in srcs.items():
            if k not in need and any(re.search(rf"^(import|from)\s+{re.escape(m)}\b", v, re.M) for m in need):
                need.add(k)
                changed = True
    return need


_NEED = _importers_of_oanda()
SKIPPED: list = []


def pytest_ignore_collect(collection_path, config):
    if OANDA_AVAILABLE or collection_path.suffix != ".py" or not collection_path.name.startswith("test_"):
        return None
    text = collection_path.read_text(errors="ignore")
    if any(re.search(rf"^(import|from)\s+{re.escape(m)}\b", text, re.M) for m in _NEED):
        SKIPPED.append(collection_path.name)
        return True
    return None


def pytest_report_header(config):
    if OANDA_AVAILABLE:
        return "oandapyV20: installed (all test modules collected)"
    return "oandapyV20: NOT installed - test modules that need it are not collected (listed in the summary)"


def pytest_terminal_summary(terminalreporter):
    if SKIPPED:
        terminalreporter.write_sep("-", "NOT COLLECTED (optional dependency oandapyV20 missing): " + ", ".join(sorted(SKIPPED)))
