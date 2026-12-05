# Reproducing the Project Alpha Phase 3 (Gate D) results

Environment: Python 3.9, `pip install -r alpha_phase0a/requirements.txt`. All commands run offline from the repository root against the stored Parquet
(`alpha_phase0a/data_platform/parquet/`); only `data_platform.py acquire` needs OANDA practice credentials. Seeds are fixed (bootstrap seed 20261205; benchmark seed 20261204).

```
.venv/bin/python -m pytest alpha_phase0a/tests -q                      # 110 passed
.venv/bin/python alpha_phase0a/canonical_reproduction.py --start 2021-12-04 --end 2026-12-04 --out alpha_phase0a/output_wp12/reproduced_signals.csv
.venv/bin/python alpha_phase0a/run_controls_v3.py                      # ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv (1,897 rows)
.venv/bin/python alpha_phase0a/wp15_gate_d_baseline.py                 # output_gate_d/baseline.json
.venv/bin/python alpha_phase0a/wp15_entry_convention_check.py          # output_gate_d/entry_convention.json
.venv/bin/python alpha_phase0a/wp15_entry_sensitivity_v2.py            # output_gate_d/entry_sensitivity_v2*.{json,csv}
.venv/bin/python alpha_phase0a/wp16_signal_effectiveness.py            # ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv, output_gate_d/wp16*.{json,csv}
.venv/bin/python alpha_phase0a/wp17_conditional_effectiveness.py       # ALPHA_CONDITIONAL_EFFECTIVENESS_RESULTS.csv, output_gate_d/wp17.json
.venv/bin/python alpha_phase0a/wp18_indicator_attribution.py           # ALPHA_INDICATOR_COMPARISON_RESULTS.csv, output_gate_d/wp18.json
```

The comparison definitions used by WP16-WP18 are frozen in `ALPHA_PHASE3_FROZEN_COMPARISONS.md` / `alpha_phase0a/frozen_phase3.py` (committed as `6ed09e3`, before any WP16-WP18 result existed).
