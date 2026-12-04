# Project Alpha — Phase 0A, WP1: Scoring Provenance

Independent investigation, run in parallel with Codex's own supplementary investigation
(`SIGNAL_SCORING_INVESTIGATION.md`, in the 2026-12-03 external audit directory). That document correctly
identified the anomaly but left it as an open provenance question ("a provenance/reproducibility finding,
not proof of a scoring defect"). This document traces it to a specific, verified cause.

## Verified facts

**1–3. Which code path generated the recent signals, which formula actually ran, raw vs. pre-weighted.**
`research/prospective_baseline/observe.py::compute_decision()` (the V1 Stage-2 observer, pinned at commit
`29c286d`, confirmed via `tests/fixtures/pinned_observer_29c286d/` and its README to be byte-identical to
what is live on the droplet at `/root/fx-signal-model-stage2-observer`) calls:

```python
sig = combine_signal(pair=pair, entry=entry_price, atr_value=float(atr_value), tech_score=float(score),
                      pestle_score=0.0, alpha=1.0, generated_at=None)
```

Confirmed directly on the droplet that V2's equivalent (`research/prospective_baseline_v2/observe.py` at
`/root/fx-signal-model-stage2-observer-v2`, commit `2233c2895a`, 2026-10-20) is explicitly documented as
"BYTE-IDENTICAL logic to v1 -- calls the same frozen `technical_score()`/`combine_signal()`, same config"
and contains the identical call. **`alpha=1.0` and `pestle_score=0.0` are passed explicitly at the call
site**, overriding `combine_signal()`'s own documented 0.6 default. With `alpha=1.0`, `combined = 1.0 *
tech_score + 0.0 * pestle_score = tech_score` exactly — this is not an approximation or a rounding
artifact, it is the literal arithmetic result. The exported `tech_score` is **raw** (the unmodified output
of `technical_score()`); `alpha=1.0` means it simply isn't attenuated on the way into `combined_score`.
This fully explains all four reported symptoms: PESTLE always 0 (hardcoded, not computed), combined equals
technical (arithmetic consequence of alpha=1.0), score range 0.46–0.50 (the real, current range of
`technical_score()`'s output — unremarkable once the above is understood), and medium confidence (0.35 ≤
0.46–0.50 < 0.60, exactly per the existing thresholds).

**4. Whether missing PESTLE evidence triggers a technical-only fallback.** **No.** There is no fallback
logic anywhere in this path — no conditional that checks for missing/stale PESTLE evidence and substitutes
technical-only. `pestle_score=0.0` is passed unconditionally, every time, regardless of whether PESTLE
evidence exists. The observer never attempts to query PESTLE or the Signal Engine at all. This is a
different and more specific finding than Codex's write-up suggested ("Zero is intentional when no eligible
recent evidence is returned" implies a conditional fallback; the verified mechanism here has no condition
at all).

**5. Whether dashboard fields are transformed or mislabelled.** **No evidence of mislabeling found.** The
stored `tech_score`, `pestle_score`, `combined_score` and `reason` fields in `performance.json` all agree
internally and with `combine_signal()`'s actual return value for the given (overridden) inputs. The
`reason` string itself (e.g. `"tech=-0.50, pestle=+0.00, combined=-0.50"`) is generated inside
`combine_signal()` from the same variables used to populate the dataclass fields — it is not a separately
recomputed or templated value, so it corroborates rather than contradicts the stored fields.

**6. Whether the Signal Engine dependency is functioning.** **Functioning, and irrelevant to this specific
pattern.** `signal-engine.service` is `active`/`running` on the droplet and its health endpoint returns
HTTP 200. However, because `observe.py` never calls into PESTLE/Signal Engine at all for its decisions,
the Signal Engine's health has zero bearing on why these 14 signals show PESTLE=0. Three other scripts —
`streaming_scanner.py`, `scanner_oanda.py`, and `src/dashboard_data.py` — do fetch a real
`pestle["pestle_score"]` value; two other scripts — `live_scanner.py` and `shadow_scanner.py` — also
hardcode `pestle_score=0.0` (but at `alpha=ALPHA` i.e. 0.6, not 1.0, so their `combined_score` does **not**
equal `tech_score`). On the current droplet, `streaming-scanner` and `scanner-oanda` are not registered
systemd units at all (not merely inactive — `systemctl show` returns empty state for both), so neither
currently runs there as a production service; `live-scanner.service` is loaded but inactive
(`InactiveEnterTimestamp=2026-12-03 22:45:30 UTC` — i.e. essentially contemporaneous with this
investigation, not informative about an earlier transition).

**7–8. When the pattern began, and whether it coincides with a configuration change.** Verified from the
raw `performance.json` export (1,461 records, 2026-08-25 through 2026-12-03): the **last record with a
nonzero PESTLE score is timestamped 2026-09-23T17:58:26.543577+00:00**. Every one of the 69 records from
2026-09-23T18:00:02Z onward has `pestle_score == 0.0`, and 68 of those 69 show `combined_score ==
tech_score` exactly (the signature of the `alpha=1.0` path specifically, not just zero-pestle generally;
one trailing record does not match this signature and is unexplained — see Limitations). This is a clean,
single transition point, not a gradual drift. **This is not a recent regression in the scoring formula
itself** — `git log` on `src/combiner.py` shows no change to `ALPHA`, the confidence thresholds, or the
core formula since its initial commit; only stop-loss width (2026-08) and a spread floor (2026-09-13) were
added, neither touching the weighting. The pinned V1 fixture (committed 2026-09-30) and the live V2
observer (committed 2026-10-20) both already contain the identical `alpha=1.0` call, so this configuration
predates and is unrelated to the Sept 23 transition. **The transition is therefore attributable to
whichever genuine-PESTLE-fetching process was contributing the other ~96.8% of historical records
(1,061 of 1,461) ceasing to write to `performance.json` around 2026-09-23T18:00 UTC** — not to a change in
`observe.py`, `combine_signal()`, or the Signal Engine.

## Hypotheses (explicitly not verified)

- The genuine-PESTLE-fetching contributor was most likely `streaming_scanner.py`, `scanner_oanda.py`, or
  `src/dashboard_data.py`'s own live-compute path — these are the only three locations in the codebase that
  fetch a real `pestle_score` rather than hardcoding it. Which one(s) actually wrote historical
  `performance.json` records, on what host, and why that stopped around 2026-09-23, was **not** established
  with direct evidence in this phase (no systemd unit for `streaming-scanner`/`scanner-oanda` was found
  active or with a recorded timestamp on the current droplet; this does not rule out them having run
  elsewhere, via cron, or manually, historically).
- It is plausible but unconfirmed that `performance.json`'s recent entries are now effectively being
  populated *only* by the two baseline research observers (v1/v2), with no live/shadow scanner currently
  contributing — this would mean the "Performance dashboard" has been silently showing only
  technical-only, research-observer signals since late September, not a representative mix.

## Limitations

- The one non-matching record among the 69 trailing zero-pestle entries was not individually diagnosed
  (budget constraint in this phase); it should be checked before any claim of "100% explained."
- This investigation did not locate the specific process/service responsible for the pre-2026-09-23
  genuine-PESTLE records, nor runtime logs from around that date (none were found in the journal window
  checked). A deployment/commit history review specifically for `streaming_scanner.py` / `scanner_oanda.py`
  / any cron configuration around 2026-09-23 would be the natural next step and was not completed here.
- Per the brief's own caution, current source code was not assumed to be what generated historical alerts
  without corroboration — the pinned-fixture README and the live V2 droplet checkout were both used as
  independent confirmation that the `alpha=1.0` call is not merely today's code but has been the deployed
  configuration since at least 2026-09-30 (v1) / 2026-10-20 (v2).

## WP1B — September 23 operational investigation (time-boxed)

Resolved directly from `git log`/`git show`, no droplet access needed; well within the ~30-minute box.

**Found: commit `b689ed81f099b187acff398965e7b1096cb52c07`, "Deploy validated cost-aware config: H4,
majors, spread-floored stop," 2026-09-23T21:23:43+01:00 (≈2026-09-23T20:23:43Z) — a few hours after the
last genuine-PESTLE record (2026-09-23T17:58:26Z), same day.** This commit:

- Adds `live_scanner.py` (a new, periodic REST-poll scanner — H4 bars, OANDA closed candles only) and its
  systemd units `setup/live-scanner.service` / `setup/live-scanner.timer` (fires every 30 minutes).
- Reverts `src/dashboard_data.py`'s `DEFAULT_PAIRS` from a 28-pair cross matrix back to the original 7
  majors.
- Repoints `setup/performance-scorer.service`'s `After=` dependency from `signal-scanner.service` to
  `live-scanner.service`.
- Its own commit message states the new config is **"tech-only (no PESTLE — untested at this scope)"**,
  deployed because a cost-aware backtest (n=75) found it was "the first configuration in this project to
  survive real transaction costs" (cost-adjusted win_rate=0.56, avg_r=+0.026) — explicitly **replacing**
  `streaming_scanner.py`'s prior "tick-driven M30/28-pair setup," which fetched a genuine
  `pestle["pestle_score"]` and blended it via `combine_signal()`'s default 0.6/0.4.

**Answers:**

1. **Which process generated the last genuine PESTLE-weighted signal?** `streaming_scanner.py`'s
   tick-driven, 28-pair, PricingStream-based scanner (real PESTLE, default alpha=0.6).
2. **Why did it stop?** It was **deliberately replaced**, same day, by `live_scanner.py` — a different,
   validated, tech-only configuration — per the commit above. Not an outage, not a crash, not a Signal
   Engine failure.
3. **Was the cessation intentional?** **Yes**, unambiguously — a tested, documented, deliberate deployment
   decision (backtested n=75 before being shipped), not an accident.
4. **Does the process remain operational?** `streaming_scanner.py` itself does not (no commits to it since
   2026-08-27; it was superseded, not merely paused — confirmed by the retired `streaming-scanner` systemd
   unit no longer existing). Its *replacement*, `live_scanner.py`, does remain operational: `live-scanner.timer`
   is `active`/`waiting` on the droplet right now, firing every 30 minutes exactly as configured in this
   commit; `live-scanner.service` itself shows `inactive`/`dead` between runs, which is expected,
   unremarkable behavior for a timer-triggered oneshot unit, not evidence of failure.
5. **Was the original combined strategy intentionally superseded by the technical-only observers?**
   Two separate things point the same direction for different reasons, and should not be conflated: (a)
   `live_scanner.py` superseded `streaming_scanner.py` on 2026-09-23 specifically because PESTLE was
   untested/unvalidated at the 28-pair scope and dropping it was part of a cost-viability fix — this is a
   dashboard/live-signal-path decision; (b) the V1/V2 `observe.py` research observers (WP1) have been
   tech-only (`alpha=1.0`) since their own inception (Sept 30 / Oct 20), independent of this commit
   entirely. Both converge on "technical-only," but via unrelated mechanisms.
6. **Does historical dashboard performance combine materially different strategies?** **Yes.** Records
   before 2026-09-23 came from a different bar timeframe (M30 tick-driven vs. H4 periodic), a different
   pair universe (28-pair cross matrix vs. 7 majors), and a different scoring blend (real 0.6/0.4 PESTLE
   blend vs. tech-only) than records after. Any performance metric computed across that boundary is
   averaging two genuinely different strategies, not a like-for-like series — this matters directly for
   WP4's hypothesis framing (see Resource management note there).
7. **Is Codex's "inactive scanner" finding relevant?** **Yes, and now fully explained.** `streaming-scanner`
   isn't just inactive — it was retired by this commit in favor of `live_scanner.py`/`live-scanner.timer`.
   Codex's observation that "the inactive scanner meant current collection could not be confirmed from
   runtime observations" is the correct symptom of exactly this intentional replacement, not a separate
   unexplained outage.

No scanner was restarted, reactivated, repaired, or reconfigured in the course of this investigation — it
was resolved entirely from git history.

## Erratum (added during Phase 0B WP4) — the attribution above is corrected, not the mechanism

This document's point 1 ("Which code path generated the recent signals") concluded `observe.py` (A1/A2)
generated the 14 signals, reasoned from the `alpha=1.0, pestle_score=0.0` signature. **That attribution
was wrong.** Phase 0B's WP4 canonical strategy register found that `live_scanner.py` (A3) *also* defines
its own `ALPHA=1.0` (shadowing `combiner.py`'s 0.6 default via a local constant, confirmed by reading the
literal assignment, not inferred) — so the signature cannot distinguish A1/A2 from A3 after all. Direct
file-provenance evidence (checked on the droplet: the signals live in `signals_log/`, which
`live_scanner.py` writes and `observe.py` never does) shows **all 14 signals were actually generated by
A3 (`live_scanner.py`), not A1/A2.** See `ALPHA_CANONICAL_STRATEGY_REGISTER.md` for the full correction.
This does not change the underlying explanation for the symptom (PESTLE=0, combined=technical is still
exactly `alpha=1.0, pestle_score=0.0`, which A3 shares with A1/A2) — only which specific process is
responsible for it. Left here rather than silently rewritten, per this project's own standard of flagging
corrections explicitly.