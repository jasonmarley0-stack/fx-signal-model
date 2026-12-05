"""Evidence exports and reproducible run manifests. No wall-clock time is recorded, so two runs of the same code, specifications, data and seeds
produce byte-identical outputs (checked by a test). Every manifest states the data provenance explicitly."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import platform
from dataclasses import asdict
from pathlib import Path
from typing import Dict, Iterable, List

import numpy as np
import pandas as pd

LAB_DIR = Path(__file__).resolve().parent
SPEC_DIR = LAB_DIR.parent / "phase4_specs"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def canonical_json(obj) -> str:
    return json.dumps(_clean(obj), indent=2, sort_keys=True) + "\n"


def write_signal_csv(path: Path, rows: List[dict]) -> None:
    cols = list(rows[0].keys()) if rows else ["signal_id"]
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow(["" if (isinstance(r[c], float) and not math.isfinite(r[c])) else (repr(r[c]) if isinstance(r[c], float) else r[c]) for c in cols])


def code_hashes() -> Dict[str, str]:
    return {f"alpha_phase0a/lab/{p.name}": sha256_file(p) for p in sorted(LAB_DIR.glob("*.py"))}


def spec_hashes(version: str) -> Dict[str, str]:
    return {f"alpha_phase0a/phase4_specs/{p.name}": sha256_file(p) for p in sorted(SPEC_DIR.glob(f"*_v{version}.json"))}


def write_run(out_dir: Path, results, config, provenance: str, spec_version: str = "1.1.0", extra: Dict[str, object] = None) -> Dict[str, object]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_hashes = {}
    summary = {}
    for r in results:
        p = out_dir / f"signals_{r.spec_id.replace('-', '').lower()}.csv"
        write_signal_csv(p, r.rows)
        out_hashes[p.name] = sha256_file(p)
        d = {k: v for k, v in asdict(r).items() if k != "rows"}
        summary[r.spec_id] = d
    sp = out_dir / "stage1_summary.json"
    sp.write_text(canonical_json(summary))
    out_hashes[sp.name] = sha256_file(sp)
    manifest = {"data_provenance": provenance, "spec_version": spec_version, "spec_hashes": spec_hashes(spec_version), "code_hashes": code_hashes(),
                "config": asdict(config), "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                "output_hashes": out_hashes, "extra": extra or {}}
    mp = out_dir / "run_manifest.json"
    mp.write_text(canonical_json(manifest))
    manifest["manifest_sha256"] = sha256_file(mp)
    return manifest
