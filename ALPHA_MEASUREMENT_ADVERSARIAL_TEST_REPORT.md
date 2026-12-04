# Project Alpha — Phase 0B, WP2A: Adversarial Test Report

`alpha_phase0a/tests/test_measurement.py` now has **30 tests** (18 from WP2 + 12 new adversarial tests for
WP2A), all passing: `pytest alpha_phase0a/tests/ -q` → **45 passed** total across the module
(4 `test_asof_candles.py` + 30 `test_measurement.py` + 11 `test_compute_forensics.py`).

Each new test is adversarial in the specific sense requested: it constructs a case designed to make the
*previous* (WP2) behavior produce a wrong or overconfident answer, and checks the hardened behavior
instead.

| Test | What it adversarially targets |
|---|---|
| `test_a_wide_gap_on_a_tuesday_is_unexplained_not_closure` | A gap wide enough to have tripped WP2's duration-only `likely_closure` rule, on a weekday with no closure evidence — must be `unexplained_gap`. |
| `test_a_gap_fully_inside_saturday_is_weekend_closure` | Confirms the new rule still correctly recognizes a genuine weekly closure (not overcorrected into flagging everything as unexplained). |
| `test_leading_gap_between_entry_and_first_bar_is_detected` | WP2's `find_evidence_gaps` ignored any gap before the first bar entirely — this constructs exactly that case. |
| `test_trailing_gap_between_last_bar_and_horizon_is_detected` | Same for the gap after the last bar to the horizon end. |
| `test_later_target_touch_is_indeterminate_if_an_earlier_unexplained_gap_exists` | The core adversarial case for point 3: a quiet, no-touch stretch, then a genuine (non-weekend) gap, then an observed target touch the next day — WP2 would have called this `resolved`. |
| `test_barrier_touch_preceded_only_by_weekend_closure_is_still_resolved` | The companion case: confirms the fix doesn't overcorrect — a gap that *is* affirmatively explained (weekend) must not block resolution. |
| `test_same_candle_ambiguity_is_not_reported_as_resolved` | Directly targets point 4 — the exact bar-spans-both-levels case, asserting the state is explicitly not `resolved`. |
| `test_fixed_horizon_price_excludes_a_bar_not_yet_closed_by_the_instant` | A bar that starts before the horizon instant but closes after it (the WP1 look-ahead bug pattern, recurring in a different function) — must return no price rather than a contaminated one. |
| `test_fixed_horizon_price_reports_close_not_high_low_average` | Distinct `close` vs. `(high+low)/2` values in the same bar, asserting the real traded/quoted value is returned. |
| `test_missed_entry_when_no_eligible_candle_within_max_delay` | A candle that exists but arrives 120s late (double the 60s tolerance) — must report `missed_entry=True`, not silently simulate a late fill. |
| `test_executable_entry_uses_open_not_a_synthetic_average` | A candle whose `open` differs from `(open+close)/2`, asserting the real quoted open is used. |
| `test_breach_bar_excursion_is_reported_as_a_bound_not_a_timed_point` | A breach bar with a deliberately huge high/low range — asserts its extreme is reported as `breach_bar_bound_r`, explicitly separate from, and not silently absorbed into, the point-estimate MFE. |

## Found-and-fixed during this pass (not pre-planned)

Two of the adversarial tests initially failed against the first draft of the fix, for reasons worth
recording:

- `test_fixed_horizon_price_reports_close_not_high_low_average` initially failed because the test itself
  requested the horizon price *before* the only candle had closed (an off-by-one in the test's own
  `hours=0` argument, not a module bug) — corrected to request the price at an instant genuinely after
  the candle's close.
- The two real reconciled classification changes (`signal_7`, `signal_11` — see
  `ALPHA_MEASUREMENT_HARDENING_REPORT.md`) were each independently verified against the raw candle series
  before being accepted, exactly because an adversarial-test mindset was applied to the *output* as well
  as the test suite: a changed classification is itself a claim that needs checking, not just a signal
  that the new code ran.

## Full suite

`pytest alpha_phase0a/tests/ -q` → **45 passed, 0 failed.** (`test_asof_candles.py`: 4, `test_measurement.py`:
30 — 18 WP2 + 12 WP2A, `test_compute_forensics.py`: 11 — unaffected by WP2A, kept for the parts of the
pipeline WP2A does not replace.) `independent_reconstruction/tests/`: 52 passed, unrelated and unaffected.