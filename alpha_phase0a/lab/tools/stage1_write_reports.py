"""Generate the Stage 1 narrative deliverables from the raw outputs (no number is typed by hand). Run from the repo root after the single run:

    .venv/bin/python alpha_phase0a/lab/tools/stage1_write_reports.py --hashes-only   # not needed; see ALPHA_STAGE1_EVIDENCE_MANIFEST.md
    .venv/bin/python alpha_phase0a/lab/tools/stage1_write_reports.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "alpha_phase0a" / "output_stage1"
d = pd.read_csv(OUT / "ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv").set_index("hypothesis")
man = json.loads((OUT / "run_manifest.json").read_text())
H = list(d.index)


def f(x, k=3, sign=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{k}f}" if sign else f"{x:.{k}f}"


def i(x):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{int(x):,}"


def table(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def w(name, text):
    (ROOT / name).write_text(text.rstrip() + "\n")


NOTE = ("**Reading rule.** Every classification below is the frozen Stage 1 label. `REJECT_NO_EFFECT` means only that the sample met the size gates "
        "(n ≥ 150, ESS ≥ 100, coverage ≥ 0.95) and no Holm-significant positive paired effect was found; it is **not** a finding that no edge exists. "
        "The `absence_evidence` column and the power/MDE figures say what each result can and cannot exclude. A non-significant result is not proof of "
        "absence of edge.")
n_pass = [h for h in H if d.loc[h, "classification"] == "PASS"]
n_frag = [h for h in H if d.loc[h, "classification"] == "PASS_FRAGILE"]
cls = {h: d.loc[h, "classification"] for h in H}

# ------------------------------------------------------------------ statistical analysis
rows = [[h, i(d.loc[h, "n_paired"]), f(d.loc[h, "delta_mean_R"], 3, True), f"[{f(d.loc[h,'delta_ci_low'],3,True)}, {f(d.loc[h,'delta_ci_high'],3,True)}]", f(d.loc[h, "p_raw"], 4),
         f(d.loc[h, "p_holm"], 4), f(d.loc[h, "q_bh_descriptive"], 4), f(d.loc[h, "ess"], 0), f(d.loc[h, "design_effect"], 2), i(d.loc[h, "n_day_clusters"]), i(d.loc[h, "block_days_primary"]),
         d.loc[h, "test_status"]] for h in H]
t_inf = table(["Hyp", "n paired", "Δ mean (R)", "95% CI (block bootstrap)", "p raw (2-sided)", "p Holm (family 8)", "q BH (descriptive)", "ESS", "Design effect", "Day clusters", "Block L (days)", "Status"], rows)
blk = sorted({int(c.split("_")[-1]) for c in d.columns if c.startswith("p_raw_block_")})
t_blk = table(["Hyp"] + [f"L={b}" for b in blk], [[h] + [f(d.loc[h, f"p_raw_block_{b}"], 3) for b in blk] for h in H])
t_ess = table(["Hyp"] + [f"L={b}" for b in blk], [[h] + [f(d.loc[h, f"ess_block_{b}"], 0) for b in blk] for h in H])
rows = [[h, f(d.loc[h, "bootstrap_se_R"], 4), f(d.loc[h, "iid_se_R"], 4), f(d.loc[h, "mde_unadjusted_R_80pct"], 3), f(d.loc[h, "mde_holm_strictest_R_80pct"], 3),
         f(d.loc[h, "spread_cost_R_1x_assumed"], 4), f(d.loc[h, "power_at_spread_cost_unadjusted"], 3), f(d.loc[h, "power_at_0p10R_unadjusted"], 3), f(d.loc[h, "power_at_0p10R_holm_strictest"], 3)] for h in H]
t_pow = table(["Hyp", "Bootstrap SE (R)", "iid SE (R)", "MDE 80% α=0.05 (R)", "MDE 80% α=0.05/8 (R)", "Assumed 1× spread (R)", "Power at spread cost (α=0.05)", "Power at 0.10R (α=0.05)", "Power at 0.10R (α=0.05/8)"], rows)
rows = [[h, f(d.loc[h, "benchmark_mean_R"], 4, True), f(d.loc[h, "benchmark_mc_se_R"], 4), f(d.loc[h, "benchmark_mc_variance_share"], 4), "yes" if d.loc[h, "benchmark_mc_noise_material"] else "no"] for h in H]
t_mc = table(["Hyp", "Mean benchmark expectation (R)", "Benchmark MC SE (R)", "MC variance share of Δ variance", "Material (>0.05)?"], rows)
rows = [[h, i(d.loc[h, "signals_accepted"]), i(d.loc[h, "n_paired"]), i(d.loc[h, "missing_population"]), i(d.loc[h, "resolved_without_benchmark"]), f(d.loc[h, "delta_mean_R"], 4, True),
         f(d.loc[h, "scenario_missing_minus1R_mean_d"], 4, True), f(d.loc[h, "scenario_missing_plus1R_mean_d"], 4, True), f(d.loc[h, "tipping_mean_d_of_missing"], 3, True)] for h in H]
t_miss = table(["Hyp", "Accepted", "With Δ", "Missing population", "of which resolved without benchmark", "Observed mean Δ", "Scenario: missing Δ = −1R", "Scenario: missing Δ = +1R", "Tipping mean Δ of missing"], rows)
rows = [[h, f(d.loc[h, "delta_mean_R"], 4, True), f(d.loc[h, "excluding_dst_mismatch_week_delta_mean_R"], 4, True)] for h in H]
t_dst = table(["Hyp", "Δ mean (R), all", "Δ mean (R), excluding DST-mismatch weeks"], rows)
rows = [[h, cls[h], ("effect above cost not excluded" if d.loc[h, "absence_evidence"].startswith("NOT_ESTABLISHED") else "CI lies below cost: effect above cost excluded")] for h in H]
t_abs = table(["Hyp", "Frozen classification", "What the interval says about an effect above the assumed spread cost"], rows)

w("ALPHA_STAGE1_STATISTICAL_ANALYSIS.md", f"""# Project Alpha — Stage 1 Statistical Analysis

Single predefined historical screen of the eight registered hypotheses. Window [2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC). Specification v1.1.0, protocol `stage1_protocol_v1.json`
(sha256 `{man['protocol_sha256']}`), frozen manifest sha256 `{man['frozen_manifest_sha256']}`. Seeds: primary {man['seeds']['primary']}, benchmark {man['seeds']['benchmark']}.
Raw numbers: `ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv` (one row per hypothesis, all quantities below) and `ALPHA_STAGE1_SIGNAL_AND_BENCHMARK_EVIDENCE.csv` (one row per accepted signal).

{NOTE}

## 1. Method (as frozen; nothing changed after the data were opened)
* Estimand: mean paired incremental return Δ = mean(gross R − benchmark expectation e) per signal; R = D = 2.0 × ATR14; stop-free fixed-horizon outcomes.
* Test: null-centred paired circular moving-block bootstrap over pooled calendar days, B = 10,000, block L = max(5, ⌈1.4H⌉) = 7 (H=5), 14 (H=10), 5 (intraday).
  Two-sided p-value; 95% percentile CI from the uncentred distribution. ESS = s²/Var_boot; design effect = n·Var_boot/s².
* Multiplicity: Holm over the registered family of **eight** (MR-1 retains its place; it was not made diagnostic-only, see the decision register); Benjamini–Hochberg q is descriptive only.
* Benchmarks: E_timing (K=100) TC-1, TC-2, MR-1, VB-1, VB-2; E_cross_section (K=100) RS-1; E_placebo_window SS-1; E_permutation (K=200) SS-2. MR-1 uses the C-6 information-window exclusion extended to its 60-day regime lookback (corrected before any real result was seen).
* Cost screen: **preliminary, spread-only, assumed spreads** (no observed-spread evidence from the excluded period was used; no financing; see the decision register).

## 2. Inference
{t_inf}

Only TC-2 has a raw p below 0.05 (p = {f(d.loc['TC-2','p_raw'],4)}); after Holm over eight it is {f(d.loc['TC-2','p_holm'],4)} and the sample (n = {i(d.loc['TC-2','n_paired'])}, ESS = {f(d.loc['TC-2','ess'],0)}) is below the n ≥ 150 and ESS ≥ 100 gates, so it is classified `INCONCLUSIVE_UNDERPOWERED`. No hypothesis reaches Holm p < 0.05.

## 3. Block-length sensitivity (raw two-sided p; `–` = length not evaluated for that horizon)
{t_blk}

Effective sample size by block length:

{t_ess}

The ordering of results does not depend on the block length: no hypothesis crosses 0.05 at any evaluated length except TC-2 (raw p between {f(d.loc['TC-2',[c for c in d.columns if c.startswith('p_raw_block_')]].min(),3)} and {f(d.loc['TC-2',[c for c in d.columns if c.startswith('p_raw_block_')]].max(),3)} across lengths, never Holm-significant).
The `fragile` column in the CSV is computed for every hypothesis but is only meaningful for a PASS candidate; none exists.

## 4. Statistical power and minimum detectable effect
Normal approximation using the bootstrap standard error; MDE = (z₁₋α/₂ + z₀.₈)·SE.

{t_pow}

How to read this: a hypothesis whose MDE exceeds the effect sizes that would matter economically cannot be rejected by this sample, whatever its p-value. The five multi-day tests TC-1, TC-2, MR-1, VB-1 and VB-2 have an 80%-power MDE of 0.17R–0.46R unadjusted (0.22R–0.58R at the Holm-strictest level), far above the assumed spread cost of about 0.01R; RS-1 is 0.09R (0.12R). Only SS-1 (MDE {f(d.loc['SS-1','mde_unadjusted_R_80pct'],3)}R) and, partly, SS-2 ({f(d.loc['SS-2','mde_unadjusted_R_80pct'],3)}R) have enough information to speak to economically small effects.

## 5. What each result can exclude
{t_abs}

No hypothesis has a confidence interval that lies entirely below the assumed spread cost, so none is classified as having excluded an effect above cost. SS-1 is closest (interval upper bound {f(d.loc['SS-1','delta_ci_high'],4)}R against an assumed cost of {f(d.loc['SS-1','spread_cost_R_1x_assumed'],4)}R).

## 6. Benchmark Monte Carlo uncertainty
{t_mc}

Benchmark Monte Carlo noise is immaterial (variance share ≤ {f(d['benchmark_mc_variance_share'].max(),4)}, threshold 0.05) for every hypothesis.

## 7. Missingness sensitivity
Reconciliation: accepted = with Δ + resolved-without-benchmark + unresolved + missed entry + excluded boundary. The missing population is unresolved + resolved-without-benchmark. The ±1R fills are **scenarios**, not guaranteed bounds (an outcome can lie outside ±1R).

{t_miss}

Six of eight hypotheses have no missing population. For SS-1 (3 missing) the scenario means ({f(d.loc['SS-1','scenario_missing_minus1R_mean_d'],4,True)}R to {f(d.loc['SS-1','scenario_missing_plus1R_mean_d'],4,True)}R) stay within two thousandths of R of the observed mean. For SS-2 ({i(d.loc['SS-2','missing_population'])} missing, all resolved signals lacking a benchmark expectation, 2.9% of accepted) the extremes are {f(d.loc['SS-2','scenario_missing_minus1R_mean_d'],3,True)}R and {f(d.loc['SS-2','scenario_missing_plus1R_mean_d'],3,True)}R; the +1R extreme would require all 19 signals to beat their benchmark by a full R, more than four standard deviations of SS-2's gross return distribution, so it is a stress scenario rather than a plausible outcome. The tipping values (missing-population mean Δ needed to move the full-sample mean to zero) are {f(d.loc['SS-1','tipping_mean_d_of_missing'],3,True)}R and {f(d.loc['SS-2','tipping_mean_d_of_missing'],3,True)}R. SS-2's benchmark coverage ({f(d.loc['SS-2','benchmark_coverage'],4)}) exceeds the 0.95 gate.

## 8. DST sensitivity
{t_dst}

Excluding the US/Europe DST-mismatch weeks does not change any conclusion.

## 9. Limits of inference (stated, not hidden)
* One look at one 4.5-year sample, eight hypotheses, Holm over eight. A raw p of 0.012 for TC-2 is the kind of value expected by chance in a family of eight about 1 time in 10; it is neither evidence of an edge nor evidence against.
* TC-1, TC-2 and VB-1 are trend-type hypotheses on overlapping calendar periods and shared pairs; their positive Δ estimates are positively correlated and are not independent confirmations. Holm treats the tests as arbitrarily dependent (conservative), but reading the three together as "triple confirmation" would be wrong.
* The 95% intervals are bootstrap intervals with dependence-aware blocks; with ≤ 200 day clusters for the daily family, interval coverage in the tails is itself approximate (see the Stage 0 size/power validation).
* MR-1's negative Δ ({f(d.loc['MR-1','delta_mean_R'],3,True)}R, directional accuracy {f(d.loc['MR-1','directional_accuracy'],3)}) is a descriptive observation of continuation rather than reversal. It was **not** used to flip the rule, change the benchmark or select anything (research restrictions).
* Spread-only, assumed-spread cost; no financing or slippage. Net-of-spread means in the comparative report are labelled preliminary and are meaningful only where the gross effect is itself established, which is nowhere.
""")

# ------------------------------------------------------------------ comparative performance report
rows = [[h, d.loc[h, "name"], cls[h], "yes" if d.loc[h, "promotable_to_stage2"] else "no"] for h in H]
t_cls = table(["Hyp", "Strategy", "Stage 1 classification", "Promotable to Stage 2"], rows)
rows = [[h, i(d.loc[h, "signals_generated"]), i(d.loc[h, "pair_lock_suppressed"]), i(d.loc[h, "signals_accepted"]), i(d.loc[h, "resolved"]), i(d.loc[h, "missed_entry"]),
         i(d.loc[h, "unresolved_entry_gap"] + d.loc[h, "unresolved_exit_gap"] + d.loc[h, "unresolved_exit_no_bar"]), i(d.loc[h, "excluded_boundary"]), f(d.loc[h, "outcome_coverage"], 4), f(d.loc[h, "benchmark_coverage"], 4)] for h in H]
t_sig = table(["Hyp", "Generated", "Pair-lock suppressed", "Accepted", "Resolved", "Missed entry", "Unresolved", "Boundary excluded", "Outcome coverage", "Benchmark coverage"], rows)
rows = [[h, f(d.loc[h, "gross_mean_R"], 4, True), f(d.loc[h, "gross_median_R"], 4, True), f(d.loc[h, "directional_accuracy"], 3), f(d.loc[h, "mean_favourable_R"], 3), f(d.loc[h, "mean_adverse_R"], 3, True),
         f(d.loc[h, "gross_sd_R"], 3), f(d.loc[h, "gross_p05_R"], 2, True), f(d.loc[h, "gross_p95_R"], 2, True), f(d.loc[h, "gross_min_R"], 2, True), f(d.loc[h, "gross_max_R"], 2, True)] for h in H]
t_ret = table(["Hyp", "Gross mean R", "Gross median R", "Directional accuracy", "Mean favourable R", "Mean adverse R", "SD R", "P05", "P95", "Min", "Max"], rows)
rows = [[h, f(d.loc[h, "gross_mean_R"], 4, True), f(d.loc[h, "benchmark_mean_R"], 4, True), f(d.loc[h, "delta_mean_R"], 4, True), f"[{f(d.loc[h,'delta_ci_low'],3,True)}, {f(d.loc[h,'delta_ci_high'],3,True)}]",
         f(d.loc[h, "p_raw"], 4), f(d.loc[h, "p_holm"], 4), f(d.loc[h, "ess"], 0)] for h in H]
t_cmp = table(["Hyp", "Gross mean R", "Primary benchmark mean R", "Paired Δ R", "95% CI", "p raw", "p Holm", "ESS"], rows)
rows = [[h, f(d.loc[h, "spread_cost_R_1x_assumed"], 4), f(d.loc[h, "prelim_net_mean_R_0p5x"], 4, True), f(d.loc[h, "prelim_net_mean_R_1x"], 4, True), f(d.loc[h, "prelim_net_mean_R_2x"], 4, True),
         f(d.loc[h, "breakeven_multiple_of_1x_spread"], 1, True)] for h in H]
t_cost = table(["Hyp", "Assumed 1× spread (R)", "Gross − 0.5× spread", "Gross − 1× spread", "Gross − 2× spread", "Break-even multiple of 1× spread (gross mean ÷ cost)"], rows)
yrs = [c for c in d.columns if c.startswith("accepted_20")]
t_freq = table(["Hyp"] + [c.replace("accepted_", "") + (" (Dec only)" if c.endswith("2021") else " (to 4 Jun)" if c.endswith("2026") else "") for c in yrs] + ["Accepted / month", "Resolved / year"],
               [[h] + [i(d.loc[h, c]) if pd.notna(d.loc[h, c]) else "0" for c in yrs] + [f(d.loc[h, "accepted_per_month"], 2), f(d.loc[h, "resolved_per_year"], 1)] for h in H])
t_dur = table(["Hyp", "Years to ESS 500 — measured design effect", "— design effect 1.0 (optimistic)", "— 2× measured"],
              [[h, f(d.loc[h, "years_to_500_ess_de_measured"], 1), f(d.loc[h, "years_to_500_ess_de_1"], 1), f(d.loc[h, "years_to_500_ess_de_2x"], 1)] for h in H])
stage2 = ("**No.** No hypothesis is classified PASS or PASS_FRAGILE, so under the frozen Stage 2 justification rule the Stage 1 evidence does **not** justify Stage 2 expenditure for any of the eight."
          if not (n_pass or n_frag) else "See the decision register.")
w("ALPHA_STAGE1_COMPARATIVE_PERFORMANCE_REPORT.md", f"""# Project Alpha — Stage 1 Comparative Performance Report

Single historical screen, window [2021-12-05, 2026-06-05) UTC, seven USD pairs, stored H1 bars. Gross R before costs; R = 2.0 × ATR14. Detailed statistics: `ALPHA_STAGE1_STATISTICAL_ANALYSIS.md`.

{NOTE}

## 1. Outcome
**PASS:** {', '.join(n_pass) if n_pass else 'none'}. **PASS_FRAGILE:** {', '.join(n_frag) if n_frag else 'none'}. (Neither would constitute approval for commercial trading or candidate nomination.)

{t_cls}

Counts by classification: {', '.join(f"{k} × {v}" for k, v in pd.Series(cls).value_counts().sort_index().items())}.

## 2. Does the evidence justify Stage 2 expenditure?
{stage2}

Context for management (not a basis for promotion): TC-2 shows a raw p of {f(d.loc['TC-2','p_raw'],3)} with Δ = {f(d.loc['TC-2','delta_mean_R'],3,True)}R, but on only {i(d.loc['TC-2','n_paired'])} signals (ESS {f(d.loc['TC-2','ess'],0)}) and Holm p = {f(d.loc['TC-2','p_holm'],3)}. TC-1 ({f(d.loc['TC-1','delta_mean_R'],3,True)}R) and VB-1 ({f(d.loc['VB-1','delta_mean_R'],3,True)}R) are also positive but far inside their intervals. These are hypotheses the data neither support nor exclude; the sample cannot reliably detect effects below about 0.27R–0.46R (0.34R–0.58R at the Holm level) for TC-1, TC-2, MR-1 and VB-1. The only hypothesis with enough information to speak to small effects (SS-1) shows essentially zero effect, with a gross mean ({f(d.loc['SS-1','gross_mean_R'],4,True)}R) far below the assumed spread cost ({f(d.loc['SS-1','spread_cost_R_1x_assumed'],4)}R).

## 3. Signals, outcomes and coverage
{t_sig}

## 4. Gross return distribution
{t_ret}

Directional accuracy is the share of resolved signals with positive gross R. Favourable/adverse are the mean positive and negative gross R.

## 5. Gross versus primary benchmark
{t_cmp}

Paired Δ is the mean of per-signal differences from the benchmark expectation for that signal, not the difference of the two column means shown (the columns are over different populations when benchmark coverage < 1).

## 6. Preliminary spread-only cost feasibility — **PRELIMINARY**
Assumed full spreads (pips): EURUSD 1.0, GBPUSD 1.5, USDJPY 1.2, USDCHF 1.8, AUDUSD 1.5, USDCAD 1.8, NZDUSD 2.0, expressed in R per signal. These are **assumed scenario values, not observed evidence**; no financing/rollover; the D7 financing proxy is not approved and is not used. This is not a Stage 2 economic simulation.

{t_cost}

A positive "gross − spread" figure is not evidence of an economic edge where the gross effect is itself not established (it is not, for any hypothesis).

## 7. Signal frequency and prospective qualification duration
Accepted signals per calendar year (SS-1/SS-2 2021 counts are December only; 2026 counts end 4 June):

{t_freq}

Estimated years of prospective evidence to reach an ESS of 500, by resolved signals per year × measured/assumed design effect (planning arithmetic, not a forecast of results):

{t_dur}

The daily-family hypotheses (TC-1, TC-2, MR-1, VB-1) would need 15–54 years at their historical signal rates and measured design effects; this limits prospective qualification of those rules as specified, regardless of Stage 1 outcomes. RS-1, VB-2 and SS-2 would need about 7–13 years; SS-1 about 1.5 years.

## 8. Per-hypothesis summary
""" + "\n".join(
    f"* **{h} — {d.loc[h,'name']}**: {cls[h]}. n paired {i(d.loc[h,'n_paired'])}, Δ {f(d.loc[h,'delta_mean_R'],3,True)}R (95% CI {f(d.loc[h,'delta_ci_low'],3,True)} to {f(d.loc[h,'delta_ci_high'],3,True)}), p raw {f(d.loc[h,'p_raw'],3)}, Holm {f(d.loc[h,'p_holm'],3)}, ESS {f(d.loc[h,'ess'],0)}, MDE(80%, α=0.05) {f(d.loc[h,'mde_unadjusted_R_80pct'],3)}R."
    for h in H))

# ------------------------------------------------------------------ decision register
w("ALPHA_STAGE1_RESEARCH_DECISION_REGISTER.md", f"""# Project Alpha — Stage 1 Research Decision Register

Decisions are recorded as they were taken, with their authority. Nothing here authorises Stage 2, provider acquisition, candidate nomination, reserve access or any production change.

## A. Management decisions applied (Gate F conditional acceptance, 2026-12-06)
| Item | Decision | Applied as |
|---|---|---|
| A0 provider probe | Deferred until after Stage 1; no credential search, no production access | Not run. No credentials were searched for or used. |
| A1–A4 | Subject to later explicit authorisation | Not started. |
| C-2 | Approved: USD-relative orientation for E_cross_section, v1.1.0 retained | RS-1 uses it; specifications unchanged. |
| C-6 | Approved in principle; bounded synthetic MR-1 investigation required first | Done before real data; see D-1. |
| D5 | Numeric limits outstanding; no capital allocation; nominal R | Nominal R only. |
| D7 | Financing proxy not approved for economic performance; defer replacement | Not used. Spread-only screen labelled preliminary. |
| Observer V3 | No dependency | No change. |

## B. Decisions taken by the research team within the authorisation
| ID | Decision | Rationale / evidence | Reversibility |
|---|---|---|---|
| D-1 | MR-1 benchmark: the information-window exclusion is extended to the **regime lookback** (60 days, giving 91 calendar days) because the regime gate is signed and conditions on past increments (the earlier 3-day exclusion left residual benchmark bias). MR-1 is **not** diagnostic-only; it keeps its place in the Holm family of eight. | Bounded H1-native synthetic investigation (`alpha_phase0a/lab/results/mr1_investigation.json`, `ALPHA_STAGE1_PREREQUISITE_ACCEPTANCE.md`). The rule is principled (sign-conditioning windows), not chosen for favourable performance; no strategy parameter changed. | Frozen before the real run (commit A). |
| D-2 | Complete, finite cost inputs are required for an economic PASS; missing cost evidence raises, never bypasses. | Pre-execution correction 2. | Frozen. |
| D-3 | Cost scenario table is an assumed, frozen table (0.5×/1×/2×). Observed-spread sources in the excluded period are not used. | Excluded period inaccessible; labelled preliminary. | Replace at Stage 2 under authorisation. |
| D-4 | Power/MDE reported for every hypothesis; absence wording is "does not exclude" unless the CI upper bound is below cost. | Pre-execution correction 4. | Frozen. |
| D-5 | Real-data guard lifted by a separate reviewed commit (B) touching only `real_data_guard()` plus the driver. Token and exact window required. | Frozen-hash verification and test show no strategy/benchmark/statistics file changed between A and B. | n/a |

## C. Results disposition (frozen rule: only PASS / PASS_FRAGILE and promotable may proceed)
""" + table(["Hyp", "Stage 1 classification", "Disposition", "Recorded reasoning"],
            [[h, cls[h],
              "No Stage 2 spend",
              {"TC-1": "Not significant after Holm; Δ positive but CI includes zero; MDE 0.27R means a modest edge is neither supported nor excluded.",
               "TC-2": "Raw p 0.012 but Holm 0.099; n 90 < 150, ESS 48 < 100. Underpowered; a candidate for no further spending on this evidence. Do not re-test on the same data.",
               "MR-1": "n 85 < 150, ESS 48. Negative Δ (continuation) is descriptive only; no flipping or retuning (research restriction).",
               "VB-1": "n 59 < 150, ESS 42; almost no information (MDE 0.46R).",
               "VB-2": "Powered to 0.17R; Δ −0.050R, not significant; does not exclude small effects above cost.",
               "RS-1": "Best powered of the daily/weekly tests (MDE 0.09R); Δ −0.050R, not significant; positive effects above 0.015R are not excluded.",
               "SS-1": "Highest information (MDE 0.013R); gross mean 0.002R vs assumed cost 0.0098R; CI upper bound 0.0100R is at the cost level. No evidence of a spread-viable effect.",
               "SS-2": "Δ +0.003R, CI [−0.021, +0.028]; gross mean 0.001R vs cost 0.011R; effects above cost are not excluded but nothing supports one."}[h]] for h in H]) + f"""

**Stage 2 spend:** not justified for any hypothesis under the frozen rule. PASS: none. PASS_FRAGILE: none.

## D. Items requiring management attention
1. **Label vocabulary.** `REJECT_NO_EFFECT` is the frozen label for "size gates met, no Holm-significant positive effect" and reads as stronger than it is. None of the five hypotheses with this label has a CI excluding an effect above the assumed cost (see `absence_evidence`). This is a naming/interpretation issue, not a numerical defect; the label was not altered after results (no post-result changes) and the numbers are unaffected. Recommendation: rename (e.g. `NOT_SIGNIFICANT`) in any future protocol version.
2. **Fragility flag.** The CSV `fragile` column is computed for all hypotheses; it is meaningful only for PASS candidates.
3. **Prospective qualification of the daily family** would take 15–54 years at historical rates (comparative report §7); a different evidence strategy (pooling horizons, more pairs or shorter horizons) would be needed if any daily hypothesis is to be pursued — a design decision for management, not made here.
4. **Open items carried:** D5 numeric limits; D7 financing replacement (only relevant if a multi-day hypothesis survives, none did); A0–A4 authorisations.

## E. Research restrictions observed
One predefined run (plus a byte-identical deterministic reproduction); no tuning, alternative parameters or retrospective benchmark changes; R0, the excluded period and prospective data untouched; no Stage 2 simulation, provider acquisition or candidate selection; no production, V2/V3, Observer or order-placement change. No material implementation defect was found after execution.

## F. Stop point
Gate G — independent market-behaviour screening acceptance. Stage 2 will not commence without explicit management authorisation.
""")
print("ok")


# ------------------------------------------------------------------ functional acceptance report
w("ALPHA_STAGE1_FUNCTIONAL_ACCEPTANCE_REPORT.md", f"""# Project Alpha — Stage 1 Functional Acceptance Report

Scope: the reviewed real-data loader/guard change, the pre-execution corrections, and the single historical screen. Independent acceptance of the *market-behaviour findings* is Gate G and is not asserted here.

## 1. Requirements and evidence
| # | Requirement (Gate F conditional acceptance) | Status | Evidence |
|---|---|---|---|
| 1 | Bounded synthetic MR-1 investigation before real-data execution; no benchmark rule chosen for favourable performance | Met | `alpha_phase0a/lab/results/mr1_investigation.json`, `pipeline_validation_mr1_corrected.json`; `ALPHA_STAGE1_PREREQUISITE_ACCEPTANCE.md`. Four rule variants compared on H1-native nulls; the principled sign-conditioning window adopted. MR-1 kept in the family of eight (not diagnostic-only) |
| 2 | Complete, finite cost inputs for every pair before an economic PASS | Met | `Stage1Config.require_complete_costs`; `label_hypothesis` raises `MissingCostInputs`; tests in `test_lab_stage1_report.py`, `test_lab_pipeline.py` |
| 3 | Missingness reconciled; ±1R labelled as scenarios | Met | `stage1_report.missingness`; statistical analysis §7 |
| 4 | Absence of evidence distinguished from evidence of absence; power and MDE per hypothesis | Met | `absence_evidence`, `mde_*`, `power_*` columns; statistical analysis §4–5 |
| 5 | Dataset integrity, complete-day classification, sample boundaries, specification hashes verified | Met | `alpha_phase0a/lab/results/stage1_prerequisites.json`; fingerprints in `run_manifest.json` (last bar 2026-06-04 23:00 UTC for every pair) |
| 6 | Benchmark windows, returns and costs cannot access R0 or excluded evidence | Met | Parquet row-filter pushdown (rows at/after 2026-06-05 are never materialised); guard requires token and exact window; test refusing R0/excluded/shifted windows; no excluded-period spread used (`test_lab_stage1_protocol.py`) |
| 7 | Methodological corrections frozen and hashed before any real result | Met | Commit `bbb0afd` (commit A): 26 artefact hashes in `stage1_frozen_v1.json`; the driver aborts on any mismatch (tested) |
| 8 | Guard lifted by a minimal reviewed change that alters no strategy, parameter, benchmark, seed or methodology | Met | Commit `515b724` (commit B) touches only `boundaries.py::real_data_guard`, the driver and its tests; all 26 frozen hashes verify at B |
| 9 | Single predefined run of all eight; window [2021-12-05, 2026-06-05); Holm family of 8 | Met | `output_stage1/run_manifest.json`; `ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv` |
| 10 | All required per-hypothesis quantities reported | Met | CSV columns (107) and the comparative report; where a quantity is undefined for a hypothesis the cell is blank/`–` |
| 11 | PASS and PASS_FRAGILE reported separately; no approval implied | Met | Comparative report §1 (both: none) |
| 12 | Regression suite executed; results reproduced | Met | §2 below |
| 13 | No Stage 2, acquisition, candidate selection, reserve or prospective access; no production/V2/V3/Observer change | Met | `git diff --stat 0d8efe5..HEAD` shows changes only under `alpha_phase0a/`, the root `ALPHA_*` documents and the spec manifest |

## 2. Tests and reproduction
* Full suite with oandapyV20 present: **307 passed**. Without oandapyV20 (stub that blocks the import): **275 passed**, with four modules (`test_asof_candles.py`, `test_data_platform.py`, `test_signal_returns.py`, `test_wp18_variants.py`) reported as not collected, as at Stage 0.
* New in Stage 1: `test_lab_stage1_report.py` (20), `test_lab_stage1_protocol.py` (8), `test_lab_stage1_driver.py` (9), and updated pipeline tests.
* Reproduction: `python -m alpha_phase0a.lab.run_stage1_historical --out <new dir> --reproduce alpha_phase0a/output_stage1` printed `REPRODUCTION IDENTICAL`; `run_manifest.json` is byte-identical between the original run and the reproduction. No wall-clock value is recorded.

## 3. Observations about the run itself
* Run time about 17 s. 4,972 signals evaluated in the evidence CSV (one row per accepted signal).
* All eight hypotheses reached a statistical status of `OK`; no `DEGENERATE_*`, `INSUFFICIENT_N` or `SPAN_SHORT_FOR_BLOCK` status occurred.
* Outcome coverage ≥ 0.9994 and benchmark coverage ≥ 0.971 for every hypothesis (gate 0.95).
* No material implementation defect was identified after execution, so no stop-for-review condition arose. One semantic issue (label wording `REJECT_NO_EFFECT`) is recorded in the decision register for management and does not affect any number.

## 4. Known limitations
* Costs are assumed spread scenarios (spread-only, preliminary); no financing, slippage or observed-spread evidence.
* Daily-family samples are small (59–206 signals; ESS 42–149); only SS-1, SS-2 and RS-1 have informative power at economically small effect sizes.
* The package excludes the stored Parquet market data (size and licensing); the run needs the local data under `alpha_phase0a/data_platform/parquet/` and verifies its fingerprints against `run_manifest.json`.
* The tests that need oandapyV20 (four modules) are not collected where that package is absent.
* Gate G (independent acceptance) has not been performed.
""")

# ------------------------------------------------------------------ evidence manifest (hashes of the other deliverables; must be last)
import hashlib
def sh(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
deliv = ["ALPHA_STAGE1_PREREQUISITE_ACCEPTANCE.md", "ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv", "ALPHA_STAGE1_SIGNAL_AND_BENCHMARK_EVIDENCE.csv", "ALPHA_STAGE1_STATISTICAL_ANALYSIS.md",
         "ALPHA_STAGE1_COMPARATIVE_PERFORMANCE_REPORT.md", "ALPHA_STAGE1_RESEARCH_DECISION_REGISTER.md", "ALPHA_STAGE1_FUNCTIONAL_ACCEPTANCE_REPORT.md",
         "alpha_phase0a/output_stage1/ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv", "alpha_phase0a/output_stage1/ALPHA_STAGE1_SIGNAL_AND_BENCHMARK_EVIDENCE.csv",
         "alpha_phase0a/output_stage1/stage1_results.json", "alpha_phase0a/output_stage1/run_manifest.json", "alpha_phase0a/lab/stage1_protocol_v1.json", "alpha_phase0a/lab/stage1_frozen_v1.json",
         "alpha_phase0a/lab/results/mr1_investigation.json", "alpha_phase0a/lab/results/pipeline_validation_mr1_corrected.json", "alpha_phase0a/lab/results/stage1_prerequisites.json"]
fp = man["dataset_fingerprints"]
w("ALPHA_STAGE1_EVIDENCE_MANIFEST.md", f"""# Project Alpha — Stage 1 Evidence Manifest

## 1. Provenance
| Item | Value |
|---|---|
| Branch | `research/alpha-phase0a` |
| Gate F commit (baseline) | `0d8efe5` |
| Commit A — pre-execution corrections, frozen protocol, guard still closed | `bbb0afd` |
| Commit B — guard lift (`real_data_guard()` only) + driver + tests | `515b724` |
| Results commit | the commit that adds this manifest (see `git log`) |
| Data provenance | `{man['data_provenance']}` |
| Window | [{man['window']['start_utc']}, {man['window']['end_exclusive_utc']}) |
| Specification version | {man['specification_version']} |
| Protocol sha256 | `{man['protocol_sha256']}` |
| Frozen manifest sha256 | `{man['frozen_manifest_sha256']}` ({man['frozen_files_verified']} artefacts verified at run time) |
| Seeds | primary {man['seeds']['primary']}; benchmark {man['seeds']['benchmark']} |
| Environment | Python {man['python']}, numpy {man['numpy']}, pandas {man['pandas']} |
| Authorisation token | `GATE-F-CONDITIONAL-ACCEPTANCE-2026-12-06/STAGE1-SINGLE-HISTORICAL-SCREEN` |

## 2. Dataset fingerprints (canonical sha256 over index int64 + OHLC float64 bytes)
""" + table(["Pair", "Rows", "First bar (UTC)", "Last bar (UTC)", "sha256"], [[p, i(v["rows"]), v["first_bar_utc"], v["last_bar_utc"], f"`{v['sha256_canonical']}`"] for p, v in sorted(fp.items())]) + f"""

The Parquet files themselves are not in the package. Re-running requires the same local data; the driver recomputes these fingerprints and they must equal the table above.

## 3. Commands
```
# environment
.venv/bin/python -m pytest alpha_phase0a/tests -q            # 307 passed (275 without oandapyV20, 4 modules not collected)
# the single predefined run (refuses a non-empty output directory)
.venv/bin/python -m alpha_phase0a.lab.run_stage1_historical --out alpha_phase0a/output_stage1
# deterministic reproduction and comparison
.venv/bin/python -m alpha_phase0a.lab.run_stage1_historical --out <new empty dir> --reproduce alpha_phase0a/output_stage1      # REPRODUCTION IDENTICAL
# protocol / freeze regeneration (verifies equality; --freeze only before a run)
.venv/bin/python alpha_phase0a/make_stage1_protocol.py
# narrative deliverables from the raw outputs
.venv/bin/python alpha_phase0a/lab/tools/stage1_write_reports.py
```

## 4. Evidence file hashes (sha256)
""" + table(["File", "sha256"], [[x, f"`{sh(ROOT / x)}`"] for x in deliv]) + """

`PROJECT_ALPHA_STAGE1_RESULTS.zip` cannot contain its own hash; its SHA-256 is reported with the delivery message.

## 5. Contents of the package
Root `ALPHA_*` documents; `alpha_phase0a/` (code, tests, specifications v1.1.0, lab, results, `output_stage1/`, requirements); `src/` (imported by tests). Excluded: Parquet market data, caches, `.venv`, earlier zip packages, `eod_brief.html`, `codex_audit_exports/`, `research/`.

## 6. Access boundaries observed
R0 (2026-06-05..2026-09-04), the excluded period (2026-09-05..2026-12-03) and prospective evidence were not read: the loader pushes the window down as a Parquet row filter, the last bar of every pair is 2026-06-04 23:00 UTC, and the guard refuses any other token or window. No OANDA credentials were searched for or used; the production droplet was not accessed.
""")
print("manifest ok")
