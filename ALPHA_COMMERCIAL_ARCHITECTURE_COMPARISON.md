# Project Alpha — Alternative Commercial Architectures (WP30)

Management's objective: **sustainable financial value**, not foreign exchange trading specifically. This note compares three models against that objective and proposes, for management review only, an evidence and qualification framework for portfolio-level strategies. Existing trade-based standards (ESS ≥ 500, PF ≥ 1.30, robust positive expectancy) are unchanged and remain mandatory for trade-based strategies; nothing below replaces them.

## 1. Assumptions I had to make (please correct)
* **What "value" means is not specified.** Two readings give different answers: (i) value to capital that Signal IQ's owner manages (net return, drawdown and tax after all costs, relative to simply holding a passive portfolio); (ii) revenue from supplying signals or portfolios to other people. Reading (ii) can bring FCA regulatory perimeter questions (advice, arranging, financial promotion) that I have not assessed and that need legal advice. I evaluate on reading (i) and flag where (ii) changes the answer.
* **Capital is unknown.** It drives instrument choice (ETFs scale down; futures margin does not) and the weight of fixed costs. I treat it as a question for management.
* **The investor is a UK retail participant** with the instrument and cost constraints in `ALPHA_MULTI_ASSET_EMPIRICAL_REVIEW.md` §4.

## 2. The three models

| | **A. Individual short-term signals** | **B. Diversified multi-asset systematic trading** | **C. Systematic portfolio construction and allocation** |
|---|---|---|---|
| What it is | Rule-based entry/exit signals on single instruments, holding minutes to days (the FX work so far) | Many markets, one rule family (trend, carry), monthly, volatility-scaled, long/short | A passive core allocation with rules for weights, rebalancing, risk limits and cost/tax-aware implementation; any tactical tilt is small and tested against the core |
| Evidence base for net value | Weak: eight FX hypotheses not established; documented intraday effects small and, where costed, negative for liquidity demanders | Moderate for the existence of trend premia (58 futures, 67 markets back to 1880); weak net-of-fee (CTAs insignificant after fees 1994–2012; Sharpe about 0.05 in 2010–18 per a secondary source) | Strongest for the default (diversified low-cost holding); active increments small and uncertain |
| Time to credible statistical qualification | Needs ≥ 31–125 trades/month; most ideas 1–60 | Trade counts meaningless (monthly, correlated); statistical proof of an IR of 0.3 would take about 70 years | Same arithmetic for any tilt; the core itself needs no proof of edge |
| Cost sensitivity | Very high (spread 5–22% of a 1–4 hour move) | Moderate; turnover low, but CFD financing (benchmark + admin fee) and roll costs matter | Low (ETF charges about 0.1–0.25% [S]) |
| Retail implementability | CFDs; about 80% of retail CFD accounts lose money (FCA) | ETFs long/flat easy; shorts, commodities and rates need futures or CFDs | UCITS ETFs in tax wrappers; easiest |
| Capital and scalability | Low capital but capacity limited by cost | Moderate | Any |
| Operational burden | Moderate (execution, monitoring) | Moderate–high (rolls, data, margin) | Low |
| Reuse of Signal IQ components | High (engine built for this) | Medium (statistics, evidence, manifests; not signal scan) | Medium (benchmarks, evidence framework) |
| Robustness to regime/decay | Low | Moderate but 2010s weak | High (diversification) |
| Compatibility with "sustainable financial value" | **Low** | **Moderate and uncertain** | **Highest probability of positive net value; incremental alpha small and unprovable** |

**Assessment.** Model C is the most compatible with sustainable financial value, mostly because it keeps costs low and avoids relying on a statistically unprovable edge. Model B is the only active model with a credible long-history evidence base, and is worth testing only as a rules-based overlay on C and judged against C. Model A should stay closed for the reasons in WP25–WP28.

## 3. Why statistical qualification is different at portfolio level
Years of monthly data needed for 80% power (one-sided 5%) to establish a Sharpe ratio, or an information ratio versus a benchmark, of:

| Annual SR or IR | 0.2 | 0.3 | 0.5 | 0.75 | 1.0 |
|---|---|---|---|---|---|
| Years | 155 | 69 | 25 | 11 | 6.2 |
| Years (two-sided 5%) | 196 | 87 | 31 | 14 | 7.8 |

Consequences:
* An active overlay worth 0.3 IR cannot be proven prospectively in any horizon management would accept, and a 24-month prospective window can only confirm an information ratio of about 2 or more (z needed 2.5 / √2 ≈ 1.8).
* Evidence must therefore come from (a) long multi-market history, (b) an economic rationale that explains why the behaviour exists and what would end it, and (c) pre-registered replication on data not used to choose the rule. Prospective trading then verifies implementation (costs, tracking, operations), not the existence of the edge.
* The 500-effective-trade requirement is not applied mechanically to portfolio rebalancing: a monthly strategy across 60 markets with 3.8–8.7 effective independent bets yields about 7–27 years to reach 500 trade-equivalents (matrix row MA1), so the rule would either be impossible or meaningless. A different, explicit standard is needed (§4); it is for management to approve.

## 4. Proposed qualification framework for portfolio-level strategies (for management review; not adopted)
**Benchmark (simple diversified passive).** A global equity UCITS ETF and a GBP-hedged global aggregate bond UCITS ETF, rebalanced annually at a fixed weight set in advance (for example 60/40 and 80/20 reported side by side), costs at the funds' ongoing charges plus an assumed spread and platform fee. Cash (SONIA-type) as the second reference. Candidate funds are noted in the matrix (PB0); ongoing charges conflict between sources and must be checked.

**Evidence classes.**
1. *Prior* — published, multi-market, multi-decade evidence and an economic rationale that includes failure conditions. Not counted statistically.
2. *Pre-registered replication* — rule fixed from the literature and frozen (hash) before any data look; tested on held-out periods and markets; trials counted. Statistical.
3. *Implementation verification* — a prospective shadow or small-live period of at least 12 months comparing realised against simulated tracking, costs and operations. Monitoring, not proof of edge.

**Metrics and tests (reuse the Stage 1 engine).**
* Net returns after realistic spreads, financing, rolls and fund charges; cost doubled as a stress.
* **Benchmark-relative:** monthly paired differences versus the passive benchmark, null-centred paired block bootstrap (`stats.paired_block_test` on monthly increments, block lengths 6, 12, 24 months), interval for annual excess return, tracking error and information ratio.
* **Absolute and risk:** maximum drawdown, time under water, worst 12 months, 5% CVaR, with differences versus the benchmark and their intervals.
* **Risk-adjusted:** Sharpe and Sortino, **deflated Sharpe ratio** and minimum-backtest-length check using the true trial count (Bailey & López de Prado) [V].
* **Effective sample size:** effective independent monthly observations (months ÷ design effect from the block bootstrap), reported with the power it implies at the effect sizes that matter; plus effective independent markets.
* **Robustness:** leave-one-asset-class-out, leave-one-decade-out (including the 2010s and 2022), one-month execution delay, cost doubling, and rule-neighbourhood stability.
* **Power reporting:** years of data needed for 80% power at the observed IR, stated next to every claim.

**Decision rule shape (thresholds are for management, not set here).** Adopt an overlay only if: (i) the pre-registered replication shows a net benefit versus the passive benchmark that survives the robustness set, (ii) the benefit is mainly in drawdown or risk if the return benefit is not demonstrable, (iii) the downside of being wrong is bounded (a tracking-error and underperformance limit versus the passive benchmark), and (iv) the shadow period confirms implementation. Failing any of these means the default is the passive benchmark.

**Reporting hygiene.** Both estimands always: absolute net return of the strategy and paired incremental return versus the benchmark; both with intervals, effective sample size and power; power to detect a positive effect separate from the probability of meeting every threshold (as in `ALPHA_COMMERCIAL_RESEARCH_CONSTRAINTS.md` §2).

## 5. Recommendation
Base the commercial architecture on **Model C** with a passive benchmark that every active claim must beat net of cost. Treat **Model B** as one pre-registered overlay hypothesis to be tested at portfolio level, not as a separate trading business. Keep **Model A** closed. See `ALPHA_NEXT_INVESTMENT_DECISION.md` for the proposed experiment and its rejection criteria.
