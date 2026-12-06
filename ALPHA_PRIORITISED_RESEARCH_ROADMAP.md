# Project Alpha — Prioritised Research Roadmap (WP33)

Desk document (2026-12-06). Companion files: `SIGNAL_IQ_GLOBAL_RESEARCH_UNIVERSE.md`, `ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md`, `ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv`, `ALPHA_MULTI_ASSET_FEASIBILITY_MATRIX.csv`, `ALPHA_MULTI_ASSET_RESEARCH_ARCHITECTURE.md`, `ALPHA_DATA_AND_EVIDENCE_REQUIREMENTS.md`. Nothing here is authorised beyond the current desk authorisation. The roadmap stops at the review gate.

## 0. How this relates to my earlier recommendation
The Strategic Review (commit `c0ee869`) recommended authorising one gate (R1, now register R02) and suspending Signal IQ research if it failed. **Management's new mandate supersedes that posture**: an unsupported hypothesis ends that investigation and preserves its findings; it does not end the programme. I accept this. The evidence has not changed; the mandate has. Two things I would still hold to, as advice rather than objection:
* **Expected return per hypothesis is low.** The library supports few retail-implementable net effects; the programme's value is mostly the compounding register, literature base and infrastructure, plus a small chance of a real overlay. That is a legitimate objective but should be judged as such.
* **Per-stream stop rules** (§4) prevent "continuing the programme" from turning into "continuing every hypothesis".

## 1. Stage definitions
| # | Stage | Output | Typical gate to next stage |
|---|---|---|---|
| 1 | Broad market and literature investigation | Library entries, register rows | Row graded; mechanism, retail route and cost evidence recorded |
| 2 | Opportunity identification | Register row with status and next step | Reaches E2 or better, or has an unusually cheap decisive test |
| 3 | Data feasibility assessment | Named series, licences, cost, point-in-time properties; desk cost arithmetic | Data obtainable within budget; cost arithmetic does not already kill it |
| 4 | Hypothesis specification | Pre-registered frozen spec, trial count, held-out segments, stop criteria | Spec review by management |
| 5 | Historical empirical research | Pre-registered tests; absolute and benchmark-relative results | Pre-specified acceptance criteria met |
| 6 | Economic feasibility | Net of retail costs, financing, tax wrapper; capital and capacity | Net benefit exceeds fixed costs |
| 7 | Independent validation | Held-out period or markets; independent re-implementation | Reproduces and survives robustness set |
| 8 | Prospective evidence collection | Shadow or small-live tracking (Observer V3 requirements) | Implementation matches simulation over at least 12 months |
| 9 | Commercial product development | Product, legal and tax review | Management decision |

Streams may sit at different stages simultaneously.

## 2. Streams, priorities and evidence behind each
Scoring is ordinal and my judgement: **Evidence** = register grade; **Value** = commercial value if real and implementable (H/M/L, caveated); **Efficiency** = how cheaply the next gate decision can be bought (3 cheap, 1 expensive).

| Rank | Stream | Register | Stage now → next | Evidence | Value | Efficiency | Needs authorisation? |
|---|---|---|---|---|---|---|---|
| 1 | **A. Literature stage 1 expansion**: full-text reads of L04, L08, L09, L13, Hsu et al., COT, announcements, risk parity, volatility-managed portfolios, calendar-anomaly data-snooping, trend 2010s, crypto post-2018, intraday momentum persistence | R04–R06, R09–R12, R15, R19, R22, R27–R32, R34, R37, R38, R40, R41, R44, R45 (E1/E2 rows) | 1 → 2 | n/a | n/a | 3 | **No** (current desk authorisation) |
| 2 | **B. Trend filter on a passive core** (portfolio-level; two literature-fixed rules; post-publication held-out) | R02, R42, R43 | 2 → 3/4 | E2 | M | 3 | **Yes**: free data after licence check, one historical test, P1 infrastructure |
| 3 | **D. FX carry and currency momentum, retail financing arithmetic** | R07, R08 | 2 → 3 | E3 gross | M | 3 | No (desk arithmetic from published financing terms) |
| 4 | **E. Intraday index momentum, retail spread arithmetic** | R20 | 2 → 3 | E3 gross | M | 3 | No (desk arithmetic from published spreads) |
| 5 | **C. Multi-asset futures trend** | R01, R03–R05, R10, R11 | 2 → 3 | E3 gross (contested) | H if net | 1–2 | Only the data-feasibility desk step now; paid data after Stream B reports |
| 6 | **F. Crypto** | R35–R37 | 1 → 2 | E2 | ? | 3 | No (literature) |
| 7 | **G. Volatility and derivatives** | R38–R41 | 1 → 2 | E2 | L–M | 3 | No (literature) |
| 8 | **H. Platform P1 build** | architecture §3 | — | — | enabler | 2 | Yes (tied to B) |
| 9 | **I. Observer V3 requirements note** | architecture §5 | — | — | enabler | 3 | No (documentation) |
| — | **J. FX H1/H4 universe** | R18, R21 | closed | E0 | none | — | n/a: preserved |
| — | Rows R13–R17, R21, R26, R39, R40 | Unsupported, decayed or rejected | preserved | — | — | — | n/a |

**Why this order.** Stream A is the cheapest way to improve every decision (18 of 46 register rows are E1 and rest partly on memory). Stream B is the only item that tests, at modest cost, a claim with long-history support in the form most suited to a UK retail participant. Streams D and E are the best-evidenced items that desk arithmetic can screen without buying anything. Stream C has the largest potential and the highest cost and statistical difficulty, so it follows B. Streams F and G widen the map; their expected retail value is low or unknown.

## 3. What each stream does next (desk only unless stated)
**A. Literature (about 3–4 weeks [A]).** Obtain full text for each E1/E2 row; record the 14 library fields; re-grade the register; add a conflicts note for each pair. First reads: L04 (the key contrary study to trend), Koijen et al. (carry), Asness–Moskowitz–Pedersen, Hsu–Taylor–Wang, post-publication trend studies, crypto after 2018, intraday momentum after 2013, and the data-snooping literature on calendar anomalies.
**B. Trend filter (2–3 weeks after authorisation [A], £0–£300).** Pre-register two rules fixed from the literature (10-month moving average; 12-month return sign), the asset set, the passive benchmark and the post-publication held-out segment; trial count 2. Report benchmark-relative net return, drawdown differences, deflated Sharpe, years-for-power. Proposed rejection criteria remain those in `ALPHA_NEXT_INVESTMENT_DECISION.md` (thresholds for management to set).
**D. FX carry/momentum arithmetic (about 1 week).** Compare the published G10 carry differentials with the published retail CFD financing terms; no data needed beyond published rate tables and product pages. Kill if the retail financing admin spread absorbs most of the expected differential.
**E. Intraday momentum arithmetic (about 1–2 weeks).** Compare the published gross edge (Sharpe 1.08, 6.67% a year, 11 ETFs, 1993–2013) with published index CFD spreads and one day of financing; check later literature for persistence. Kill if the edge net of spread is below zero on conservative spreads.
**C. Futures trend (desk, about 1 week).** Document the retail route (micro futures versus CFD versus ETC), costs and licences; no purchase.
**F, G. Crypto and volatility (about 1 week each).** Post-2018 evidence, net-of-cost evidence, UK access and ETN costs; options access and costs for the variance risk premium.
**H. Platform P1 (10–14 working days [A]).** Only when B is authorised.
**I. Observer note (1–2 days).** Documentation of shadow-tracking requirements.

## 4. Stop rules per stream (conclude the investigation and preserve it; programme continues)
| Stream | Conclude and preserve if |
|---|---|
| A | A row's full text shows no effect, a cost wipe-out, or an unreplicated claim: status becomes REJECTED or UNSUPPORTED with the evidence recorded |
| B | Held-out result fails the pre-registered criteria, or the benefit depends on one episode, or fixed costs exceed the expected benefit |
| C | Net-of-cost retail route fails, or B shows no benefit from the same effect, or paid data costs exceed what management will fund |
| D | Retail financing consumes most of the published differential |
| E | Net-of-spread edge is not positive on conservative spreads, or later literature shows decay |
| F–G | No net-of-cost retail route exists |
| Any | A new finding changes a row's grade: the register is edited, never deleted |

**Programme-level review.** Quarterly register review; annual decision on whether the programme's expected value justifies its expenditure; trial ledger reviewed each time a Stage 5 study is proposed.

## 5. Open directions that can run in parallel
Streams A, D, E, F, G, I are desk-only and independent; they can all be open at once. Only B (and later C) involve historical tests and so share the trial ledger and the data-access guard; run at most one Stage 5 study at a time so that results and trial counts stay interpretable.

## 6. Budget and effort summary [A]
| Item | Effort | Cash |
|---|---|---|
| Desk streams A, D, E, F, G, I and the C desk step | about 7–9 weeks of one researcher | £0 |
| Stream B plus platform P1 | about 3–4 weeks | £0–£300 |
| Stream C after B (if justified) | about 8–12 weeks | about £250–£3,000 a year in data; broker and capital excluded |
Effort figures are estimates and could be wrong by a factor of two.

## 7. Decisions requested
1. **Approve the register and its scales as permanent programme artefacts**, including the rule that rows are re-graded, not deleted.
2. **Confirm the desk-only streams** (A, D, E, F, G, I) as the next work.
3. **Authorise or decline Stream B** with its free data acquisition (after licence check), one pre-registered historical test and the P1 platform build, and set or amend the rejection thresholds.
4. **What is "value"?** Net return on managed capital, or revenue from supplying signals or portfolios to others? The second raises FCA perimeter questions that need legal advice and would change which streams matter.
5. **Capital and wrapper** (order of magnitude; ISA/SIPP/GIA/company), since fixed costs and tax change the economics of every stream.
6. **Tolerance for paid data and a futures broker** if Stream C clears Stage 3.
7. **Observer V3:** confirm that no change is wanted now and that the requirements note (Stream I) is sufficient.

## 8. Limits
Priorities are judgement on thin evidence; effort and cash figures are my estimates; 18 register rows are unverified background and may be re-graded sharply in either direction after Stream A; no data, backtest, provider or credential was used.
