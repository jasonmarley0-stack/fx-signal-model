"""Build PROJECT_ALPHA_STAGE0_ACCEPTANCE.zip deterministically from a git commit (default HEAD), so the archive is exactly what is committed.

Included: the root ALPHA_* evidence documents, alpha_phase0a/ (code, tests, specifications, lab, outputs, requirements), src/ (imported by the tests).
Excluded (stated in the manifest): the stored Parquet market data (alpha_phase0a/data_platform/parquet/), caches, the `.venv`, old zip packages,
eod_brief.html and other repository files that are not part of Project Alpha. Entries are sorted and carry a fixed timestamp.

    .venv/bin/python alpha_phase0a/build_stage0_package.py [--commit HEAD] [--out PROJECT_ALPHA_STAGE0_ACCEPTANCE.zip]
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EXCLUDE_PREFIXES = ("alpha_phase0a/data_platform/parquet/", "alpha_phase0a/cache", "alpha_phase0a/output/")
FIXED_TIME = (2026, 12, 5, 0, 0, 0)


def selected(path: str) -> bool:
    if any(path.startswith(p) for p in EXCLUDE_PREFIXES):
        return False
    if "/" not in path:
        return path.startswith("ALPHA_") and path.endswith((".md", ".csv"))
    return path.startswith(("alpha_phase0a/", "src/"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default="HEAD")
    ap.add_argument("--out", default=str(REPO / "PROJECT_ALPHA_STAGE0_ACCEPTANCE.zip"))
    a = ap.parse_args()
    files = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", a.commit], cwd=REPO, text=True).splitlines()
    names = sorted(f for f in files if selected(f))
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            data = subprocess.check_output(["git", "show", f"{a.commit}:{n}"], cwd=REPO)
            zi = zipfile.ZipInfo(n, FIXED_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, data)
    h = hashlib.sha256(Path(a.out).read_bytes()).hexdigest()
    print(f"{len(names)} files, {Path(a.out).stat().st_size} bytes\nsha256 {h}")


if __name__ == "__main__":
    main()
