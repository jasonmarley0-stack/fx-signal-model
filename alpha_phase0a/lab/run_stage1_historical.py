"""The single authorised historical screen of the eight registered hypotheses (Gate F conditional acceptance, Stage 1).

    .venv/bin/python -m alpha_phase0a.lab.run_stage1_historical --out alpha_phase0a/output_stage1            # THE run
    .venv/bin/python -m alpha_phase0a.lab.run_stage1_historical --out /tmp/repro --reproduce alpha_phase0a/output_stage1   # deterministic re-run + comparison

Order of operations (all of it deterministic; no wall-clock value is recorded):
  1. verify the frozen-artefact hashes in stage1_frozen_v1.json (strategies, benchmarks, statistics, specifications, protocol) -> abort on any mismatch;
  2. load stored H1 for the seven USD pairs inside the authorised window only (real_data.py; guard needs the Gate F token and the exact window);
  3. build daily bars with the versioned holiday calendar, run the eight hypotheses (specification version 1.1.0, protocol stage1_protocol_v1.json);
  4. Holm over the registered family of eight; classify; write the CSV/JSON evidence and a manifest with dataset fingerprints.
The run refuses to write into a non-empty output directory (one predefined run); a crash before any output is written is a defect fix, not a second run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "alpha_phase0a")]
from alpha_phase0a.lab import boundaries as bd, daily, evidence, pit, stage1, stage1_export as ex  # noqa: E402

LAB = Path(__file__).resolve().parent
PROTOCOL = LAB / "stage1_protocol_v1.json"
FROZEN = LAB / "stage1_frozen_v1.json"
ORDER = ["TC-1", "TC-2", "MR-1", "VB-1", "VB-2", "RS-1", "SS-1", "SS-2"]


def verify_frozen() -> dict:
    fr = json.loads(FROZEN.read_text())
    bad = {k: v for k, v in fr["sha256"].items() if evidence.sha256_file(ROOT / k) != v}
    if bad:
        raise SystemExit(f"FROZEN ARTEFACT CHANGED since the freeze; refusing to run: {sorted(bad)}")
    return fr


def build_config(proto: dict) -> stage1.Stage1Config:
    r = proto["run"]
    sp = {pair: v["price_units"] for pair, v in proto["cost_scenarios"]["assumed_primary_full_spread"].items()}
    return stage1.Stage1Config(n_resamples=r["n_resamples"], seed=r["primary_seed"], n_min=r["n_min"], ess_min=r["ess_min"], alpha=r["alpha"],
                               coverage_min=r["coverage_min"], bench_coverage_min=r["benchmark_coverage_min"], family_size=r["family_size"],
                               spread_primary=sp, require_complete_costs=True, diagnostic_only=tuple(proto["diagnostic_only"]), sensitivity=True)


def run(out: Path, authorisation: str = bd.STAGE1_AUTHORISATION) -> dict:
    import spec_registry as sr
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} is not empty: one predefined run; use --reproduce into a new directory")
    fr = verify_frozen()
    proto = json.loads(PROTOCOL.read_text())
    cfg = build_config(proto)
    window = bd.SampleWindow(pd.Timestamp(proto["window"]["start_utc"]), pd.Timestamp(proto["window"]["end_exclusive_utc"]))
    h1, fps = stage1.load_real_market(authorisation, window)
    cal = daily.HolidayCalendar.load()
    dd = daily.build_daily({p: daily.normalise_h1(df) for p, df in h1.items()}, cal)
    md, tcal = pit.MarketData(h1, dd), daily.TradingCalendar(cal)
    specs = {s["id"]: s for s in sr.load_specs(proto["specification_version"])}
    ordered = [specs[i] for i in ORDER]
    results = stage1.run_stage1(ordered, md, tcal, window, dd.closure_slots, cfg)
    out.mkdir(parents=True, exist_ok=True)
    names = {s["id"]: s["name"] for s in ordered}
    rows = [ex.flatten_result(r, names[r.spec_id], cfg.family_size) for r in results]
    cols = list(dict.fromkeys(k for r in rows for k in r))
    ex.write_signal_csv(out / "ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv", [{c: r.get(c) for c in cols} for r in rows])
    sig_rows = []
    for r in results:
        for x in r.rows:
            sig_rows.append({"hypothesis": r.spec_id, **x})
    ex.write_signal_csv(out / "ALPHA_STAGE1_SIGNAL_AND_BENCHMARK_EVIDENCE.csv", sig_rows)
    (out / "stage1_results.json").write_text(evidence.canonical_json({r.spec_id: {k: v for k, v in r.__dict__.items() if k != "rows"} for r in results}))
    out_hashes = {p.name: evidence.sha256_file(p) for p in sorted(out.glob("*")) if p.is_file()}
    manifest = {"data_provenance": "STORED_H1_HISTORICAL_SAMPLE_WINDOW_ONLY", "window": proto["window"], "dataset_fingerprints": fps,
                "specification_version": proto["specification_version"], "spec_hashes": evidence.spec_hashes(proto["specification_version"]),
                "protocol_sha256": evidence.sha256_file(PROTOCOL), "frozen_manifest_sha256": evidence.sha256_file(FROZEN), "frozen_files_verified": len(fr["sha256"]),
                "code_hashes": evidence.code_hashes(), "config": cfg.__dict__, "seeds": {"primary": cfg.seed, "benchmark": proto["run"]["benchmark_seed"]},
                "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__, "output_hashes": out_hashes}
    (out / "run_manifest.json").write_text(evidence.canonical_json(manifest))
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--reproduce", default="", help="existing output directory to compare hashes against")
    a = ap.parse_args(argv)
    m = run(Path(a.out))
    if a.reproduce:
        ref = json.loads((Path(a.reproduce) / "run_manifest.json").read_text())["output_hashes"]
        diff = {k: (ref.get(k), v) for k, v in m["output_hashes"].items() if ref.get(k) != v}
        print("REPRODUCTION", "IDENTICAL" if not diff and set(ref) == set(m["output_hashes"]) else f"DIFFERENT: {sorted(diff)}")
        return 0 if not diff else 1
    print(f"wrote {len(m['output_hashes'])} files to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
