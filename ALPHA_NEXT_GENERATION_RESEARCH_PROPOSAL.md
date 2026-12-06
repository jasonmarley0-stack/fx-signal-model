# Project Alpha — Next-Generation Research Proposal (WP28)

Companion files: `ALPHA_COMMERCIAL_RESEARCH_CONSTRAINTS.md` (the arithmetic), `ALPHA_EMPIRICAL_MARKET_BEHAVIOUR_REVIEW.md` (the literature), `ALPHA_NEXT_GENERATION_FEASIBILITY_MATRIX.csv` (eleven directions, with ranges and assumptions; reproducible with `alpha_phase0a/lab/tools/wp27_feasibility.py`). No strategy is specified here and nothing was backtested.

## 1. Recommendation
**Do not start another strategy family on the seven USD pairs at H1–H4.** None of the eleven directions examined is sufficiently promising once frequency, cost, evidence and data availability are put together under management's constraints. The only literature-supported, recent, intraday-testable finding (USD returns around the major fixes) is frequency-feasible but fails the effect-versus-cost test by a margin the published numbers already show. Manufacturing further rules would spend the remaining unspent evidence on ideas with a low prior.

The decision I ask for is therefore **stop, or authorise a bounded step to broaden the evidence base**, not a new rule set. Details and options in §5.

## 2. Why the constraints bite — the three-way squeeze
1. **Frequency.** ESS 500 in ≤ 24 months needs about 31–125 resolved trades a month (DE 1.5–6); in 12 months, 63–250. The eight screened hypotheses produced 1–60 a month; only SS-1 reached the 24-month level.
2. **Cost.** At horizons that give enough trades (1–4 hours) a 1–2 pip spread is 5–22% of a typical move, so the gross effect must be 0.15–0.32 sd.
3. **Evidence.** Documented intraday FX effects are much smaller than that (see §3) and generic technical rules show no net excess return in the studies reviewed.

Pairs do not rescue frequency: seven USD pairs are worth 1.35–2.5 independent trades per simultaneous seven, and cross pairs add none.

## 3. The strongest candidate, and why it does not clear the bar
**Direction F1 — USD appreciation into, and reversal after, the Tokyo, ECB-Frankfurt and London fixes** (Krohn, Mueller & Whelan, *J. Finance* 2024). Literature-supported, USD pairs, multi-hour windows, H1 data already stored, statistically very strong over 1999–2019, and structurally frequent (≈ 300–440 pair-windows a month; ESS 500 reachable in about 4–10 months even at DE 3.5–6).

| Item | Value |
|---|---|
| Effect documented, whole sample | ≈ 2.5 bp per window per day ≈ 2.7 pips on EURUSD ≈ 0.125 sd of a 6-hour move |
| Effect documented, 2014–2019 | ≈ 0.6–1.2 bp ≈ 0.7–1.4 pips ≈ 0.03–0.06 sd, with the Tokyo reversal "notably smaller" |
| Gross effect needed for PF 1.30 at 1–2 pip spread (σ ≈ 20–25 pips) | **2.7–5.1 pips ≈ 0.14–0.20 sd** |
| Paper's own cost result (published manuscript) | Client-market (liquidity-demanding) trade: cost-adjusted returns significantly negative; dealer liquidity provision: positive and strongly significant. The 2021 working paper had reported positive net returns at 50% of quoted spreads (Sharpe 0.12–1.03, not a PF); not verified in the published text |

The documented effect is about 1–2× too small to deliver PF ≥ 1.30 on the whole-sample average and about 2–7× too small on the 2014–2019 subsample. Historical power is not the issue (the 54-month sample would have ESS of roughly 2,600–6,800 and could detect the documented effect); the issue is that the effect that can be detected is not the effect that is commercially sufficient. Two facts could change this verdict, and neither needs a backtest: (a) the published full text's per-pair magnitudes after 2019, and (b) observed retail spreads by time of day at the execution venue (requires the deferred A0–A2 authorisations). If spreads were at or below about 0.3–0.5 pips and the post-2019 effect matched the full-sample magnitude, F1 would sit at about the threshold on the whole-sample magnitude and below it on the 2014–2019 magnitude.

## 4. Everything else, in one line each
(See the matrix for numbers.)
* **F2 local-hours depreciation, F3 morning-to-NY continuation:** already screened (SS-1, SS-2); not re-proposed.
* **F4 month-end hedging flows:** about 12 events a year; ESS 500 would take 21–83 years.
* **F5 announcement surprises:** literature-supported, but needs point-in-time consensus data, one-minute data and release-time spreads, none of which we have or may acquire.
* **F6 generic H1/H4 trend or reversal rules:** high frequency; the literature is mixed (intraday rules: no excess return after costs, Neely–Weller; daily rules: substantial predictability in Hsu–Taylor–Wang, cost treatment unverified) and repeatedly warns about data snooping; any new rule in this family would be manufactured, not evidence-led.
* **F7 round-number clustering:** literature-supported but dated; needs M5/M15 history for the sample window, which is not stored.
* **F8 volatility expansion, F9 session-open breakout:** speculative (no primary support found); not recommended.
* **F10 cross-currency lead-lag:** sub-minute; infeasible at H1 and retail latency.
* **F11 currency momentum:** monthly; infeasible on frequency (RS-1 already weekly).

Literature-supported: F1, F2, F4, F5, F7, F11 (with limits above). Speculative: F3, F8, F9. Literature mixed or against: F6 (mixed), F10 (against for tradability).

## 5. Options
| Option | What it is | Cost | Chance it produces a qualifiable strategy (my judgement) | Recommendation |
|---|---|---|---|---|
| **A. Stop new strategy research on the current universe** | Close Stage 1; keep the engine, evidence, ledger and unresolved findings; revisit only if the constraints or data change | None | n/a | **Recommended default** |
| **B. Bounded broadening feasibility (WP29)** | A desk study to establish, before any data purchase, whether instruments with more independent shocks (non-USD-linked FX, indices, metals, commodities as offered by the execution venue) could meet the frequency, cost and evidence tests. Needs: primary-source literature for those instruments (none reviewed here), observed spreads (requires the deferred provider/credential decision), and a revised dependence model | Desk time plus later data and authorisation costs | Unknown; broadening raises independent trade counts but also changes the cost structure, and I have no verified evidence of edge for any such instrument | Reasonable if management wishes to continue |
| **C. Test F1 anyway as a falsification** | One pre-registered, fix-time hypothesis family of two (pre-fix leg, post-fix reversal) on the stored H1 data, Holm over the new family plus ledger | Small (engine reuse; add a London/Frankfurt/Tokyo clock) | Low: the published magnitudes already fall short of PF 1.30, so the likely outcome is "effect present, uneconomic" | Not recommended before the two facts in §3 are known |

If B or C is chosen, the rules would be specified only after management review. They would be fixed from the literature before any look at the sample, with stated kill criteria: stop if the observed spread-adjusted gross effect needed for PF 1.30 exceeds the documented effect, or if qualification time exceeds 24 months at DE ≥ 3.

## 6. What would change this recommendation
* Observed retail spreads materially below the assumed 1–2 pips for the intended instruments and times.
* A verified post-2019 effect of at least 0.15 sd per trade on an instrument set whose shocks are not dominated by one factor.
* A management decision to relax the PF or time constraints (I do not recommend lowering the evidence standards; the constraints doc shows what each costs).

## 7. Decisions requested
1. Choose A, B or C (my recommendation: A, or B if the programme is to continue).
2. If B: authorise a desk-only WP29; separately decide whether the deferred A0–A2 provider and credential work is to be opened for observed spreads.
3. Confirm the three planning conventions in the constraints note (500-ESS floor with stated power, DE 3–6 for USD-common-factor rules, no cross pairs for signal counts).

## 8. Limits of this assessment
Most sources were checked at abstract level; one working paper was read in full from a PDF text layer (numbers to be confirmed against the published paper). All frequencies, design effects, volatilities and spreads are assumptions with stated ranges; effect sizes come from the cited papers or from Stage 1 and are not forecasts. No new historical tests were run, no reserved or prospective evidence was touched, and no provider, credential, production or strategy change was made.
