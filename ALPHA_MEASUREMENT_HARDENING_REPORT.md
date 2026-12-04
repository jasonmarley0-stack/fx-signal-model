# Project Alpha — Phase 0B, WP2A: Measurement Hardening

Addresses all ten independent-review findings on `measurement.py` before it is used for historical
backtesting. Phase 0B's original (WP2) results are preserved untouched;
`ALPHA_CORRECTED_RECENT_TRADE_FORENSICS_V2.csv` is a new, versioned output.

## Fixes, numbered to the review

1. **Duration alone cannot establish closure.** `is_within_known_weekly_closure()` checks a gap against
   the one affirmative signal available without a full market calendar (Phase 1/WP5's job): the standard
   Friday 21:00 UTC–Sunday 21:00 UTC FX weekly closure. A wide gap that does **not** overlap this window
   is labeled `unexplained_gap`, never `weekend_closure`, regardless of width. Verified: a multi-hour
   mid-week (Tuesday) gap is `unexplained_gap`; a gap fully inside Saturday is `weekend_closure`.
2. **Leading/trailing gaps, not internal only.** `find_evidence_gaps()` now takes `entry_time`/`horizon_end`
   and checks the gap from entry to the first observation and from the last observation to the horizon
   end, each separately labeled `boundary="leading"|"trailing"`.
3. **A later barrier cannot be "resolved" past an earlier unexplained gap.** `classify_window()` now
   checks for any `unexplained_gap` occurring before the observed barrier touch; if one exists, the
   state is `indeterminate_earlier_evidence_gap`, not `resolved` — an unseen stop could have fired first.
   A `weekend_closure` gap before the touch does **not** block resolution (no trading occurred in it by
   definition).
4. **Same-candle ambiguity is its own state.** `indeterminate_same_candle_ambiguity`, never folded into
   `resolved` — the conservative stop-first simulation is preserved for anyone who wants it, but it is no
   longer reported as a determined outcome.
5. **Fixed-horizon price uses a fully-closed bar and a real price.** `fixed_horizon_price()` now requires
   `end_utc <= target_instant` (not `start_utc`) and returns the bar's `close` (never a synthetic
   high/low average, which is not a price anyone could have observed).
6. **Executable entry: real price, explicit missed-entry handling.** `executable_entry_estimate()` now
   returns the first eligible candle's `open` (a real quoted price), reports the actual
   `simulated_entry_time_utc`, and returns `missed_entry=True` with no fabricated price if no eligible
   candle exists within `MAX_ENTRY_DELAY_SECONDS=60`.
7. **Barrier evaluation starts from the simulated entry, not the signal timestamp.** The driver
   (`compute_hardened_forensics.py`) computes the executable entry first and passes *that* timestamp into
   `classify_window`/`boundary_safe_bars`/`chronological_first_barrier`/`excursions`, never the raw
   `logged_at`.
8. **Breach-bar excursions reported as a bound, not a timed point.** `excursions()` accepts
   `breach_bar_time`; that bar's own high/low is excluded from the running MFE/MAE point estimate and
   reported separately as `breach_bar_bound_r` (favorable/adverse bounds, explicitly flagged as
   intrabar-order-unknown). Bars strictly before the breach bar remain ordinary point estimates.
9. **Thresholds reviewed, not re-tuned.** `S5_GAP_THRESHOLD_SECONDS=60` and
   `FRESHNESS_TOLERANCE_SECONDS=120` are unchanged in value but now carry an explicit docstring
   distinguishing "no new tick occurred" (not evidence loss; OANDA only emits an S5 bucket when ticks
   occur) from "retrieval loss" — and an explicit statement that this distinction cannot be made with
   certainty from this feed alone (no volume/tick-count signal), and that neither threshold was chosen
   with reference to any profitability outcome.
10. **Adversarial tests for every point above** — see `ALPHA_MEASUREMENT_ADVERSARIAL_TEST_REPORT.md`.

## Re-scored result and reconciliation: `ALPHA_CORRECTED_RECENT_TRADE_FORENSICS_V2.csv`

2 of 14 `window_state` classifications changed from the WP2 (V1) result:

| Signal | V1 (WP2) | V2 (WP2A) | Verified genuine? |
|---|---|---|---|
| `signal_7.json` (NZDUSD) | `incomplete_evidence` | `missed_entry` | **Yes** — the first bid-side (entry side for this short) quote after the signal doesn't appear for ~4 minutes, well past the 60s delay tolerance; checked directly against the raw candle series. |
| `signal_11.json` (EURUSD) | `resolved` (target) | `indeterminate_earlier_evidence_gap` | **Yes** — three unexplained gaps (65–350s, none overlapping the weekend-closure window — same Dec 2 ~22:00–23:19 UTC rollover-hour pattern already seen in `signal_2`'s disputed case) occur on 2026-12-02, all before the target touch observed on 2026-12-03T14:43:15Z. An unseen stop touch during any of those gaps cannot be ruled out. |

Both reconciled changes were independently checked against the raw candle data before being accepted
into this report, not taken on the pipeline's word alone.

The remaining 12 classifications are unchanged — `resolved` signals stayed `resolved` (none had an
earlier unexplained gap or same-bar ambiguity), `incomplete_evidence`/`pending` stayed as determined in
WP2.

## Reproduction

```
python3 alpha_phase0a/compute_hardened_forensics.py
python3 -m pytest alpha_phase0a/tests/ -q
```