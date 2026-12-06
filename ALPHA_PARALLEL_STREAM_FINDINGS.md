# Project Alpha — Parallel Desk Stream Findings (Streams A, C, D, E, F, G, I) and Prioritised Next Actions

2026-12-06. Desk research only: no data downloaded, no backtest, no account, credential or order. Evidence tags as in `ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md` (FT targeted passages, FT-a abstract/intro, AB abstract, S secondary, B background unverified, A assumption, I interpretation, V verified on an official page). Companion files updated in this delivery: the library (L35–L39, §6–§8), the register (52 rows, schema v2), the multi-asset matrix, plus new commercial and capital files. **No stream's outcome is a programme-level verdict**: a stream that fails is concluded and preserved, and the others continue.

**Standing cautions applied throughout.** (1) Returns earned by liquidity providers, institutional funds or leveraged futures portfolios are not equated with retail-achievable returns: each register row now carries `implementer_class_of_evidence`. (2) Correlations and design effects in the matrix are scenarios, not estimates. (3) Sharpe ratios, information ratios and benchmark-relative power are separate quantities (separate matrix columns; separate functions in `portfolio_lab`). (4) Prospective evidence adds implementation and economic information but has statistical limits; it cannot prove a weak edge.

---
## Stream A — Literature expansion
**Done.** Added L35 (Georgopoulou–Wang time-series momentum across equity and commodity markets, 1969–2015), L36 (Cederburg et al., volatility-managed portfolios: contrary), L37 (Fieberg et al., crypto trend factor, 3,000+ coins, 2015–2022), L38 (Zarattini–Aziz–Barbon intraday momentum), L39 (FCA crypto ETN rules). Full text was retrieved and targeted passages read for these; all are tagged FT-a because I read abstracts and introductions plus targeted passages for the numbers cited.

**What changed in the evidence.**
* *Contrary evidence found:* L36 (real-time volatility-managed portfolios do not systematically beat unmanaged ones; the paper blames structural instability). R41 was re-graded E1 → E2 and its status set to CONTESTED; the pro-side study (Moreira–Muir) is still unread.
* *Trend existence strengthened, net economics not:* L35 extends time-series momentum to equity and commodity markets 1969–2015, but it overlaps the earlier samples, ends in 2015, and is silent on costs in the passages read.
* *Commercial authorship matters:* L38's unlevered rule had a Sharpe of 0.61 and slightly underperformed passive SPY; the 19.6% a year, Sharpe 1.33 headline uses a volatility-target overlay with leverage up to 4x. It is a different strategy from the Gao et al. rule and does not show persistence of that effect.
* *Not obtainable at full text:* HLWZ (L04), Asness–Moskowitz–Pedersen, Koijen et al., Hsu–Taylor–Wang, McLean–Pontiff, Jacobs–Müller. Per D2 each is now recorded as a **precise empirical question** (library §6) rather than assumed null.
* *Backlog (D2, literature only, no engineering):* machine learning and return prediction (R47), alternative data (R48), cross-market predictive relationships (R49), market regime identification (R50), multi-strategy portfolio construction (R51). New implementation row R52 (UK crypto ETN access).

**Still to do (Stream A):** author-version full text of L04; Moreira–Muir; post-2018 crypto replication; data-snooping literature on calendar effects; trend in the 2010s beyond secondary sources.

---
## Stream C — Multi-asset futures feasibility (not dependent on R02)
**Retail route facts (S unless stated).** Micro index futures carry an exchange fee of about USD 0.35 a contract; an E-mini all-in cost is about USD 2.25 a contract. Futures carry no overnight funding but roll quarterly. Data: Norgate futures history listed at USD 270 a year in one source and USD 30 a month in another (official page blocked; unresolved); Databento from USD 0.50/GB on the vendor page against about USD 2/GB in a third-party comparison; retained-historical-use licence terms unclear.

**Granularity arithmetic [A, using an assumed S&P 500 level of 6,500 and a micro-contract multiplier of USD 5 per index point [B, to verify]]:** one micro S&P contract is about USD 32,500 of notional. A diversified trend portfolio holding even six such micro contracts is about USD 195,000 notional, so at capital below roughly £50,000 the futures route forces leverage or a handful of positions that fall well short of the 20–60 market diversification on which the published evidence rests. This is arithmetic from assumptions, not a finding about returns.

**Statistical position.** With an assumed effective 3.8–8.7 independent bets across 60 markets (a **scenario**, from the matrix), prospective proof remains infeasible: a benchmark-relative information ratio of 0.3 needs about 70 years for 80% power.

**Finding.** Existence evidence is the strongest in the library (L01–L03, L35) but it is gross, institutional and statistically contested (L04, abstract-level). Net retail feasibility is **unestablished, not rejected**. Precise question: *after costs and for instruments a UK retail account can hold, does diversified multi-asset trend retain a positive risk-adjusted return since 2009, and does the L04 critique survive full-text reading?*

**Next (no purchase):** read L04; write a D6 business case only if R02's outcome or an independent reason justifies futures data (template below).

---
## Stream D — FX carry and currency momentum economics
**Published evidence.** Carry and currency momentum earn significant gross returns in the studies read (L18, L19, L20), with large drawdown and crash risk (L19) and costs that are significant for momentum (L18).
**Retail financing arithmetic [S, conflicting].** UK CFD financing is the benchmark rate plus an admin fee; one IG schedule example uses 3.4% in total; another source gives an admin fee of 0.8–1.5% (basis unspecified, in conflict). Decision rule that does not depend on the conflict: a pair-direction is carry-positive on a CFD only if the interest differential exceeds the admin fee (and any spread-cost amortisation); at a 1.5% fee, any pair whose differential is smaller is carry-negative before spreads. I did **not** retrieve current G10 policy rates, so I cannot say which pairs currently clear the hurdle.
**Finding.** Gross evidence supports the effect; for a retail CFD implementation the admin fee consumes an unknown share of the differential, which is exactly what Stream D's stop rule tests. **Status: open.** Precise question: *does any G10 pair-direction have a differential exceeding the retail admin fee plus spread by a margin that survives crash risk?* The ISA/SIPP wrappers probably do not permit FX CFDs [UNVERIFIED], so the wrapper question matters here.
**Next:** retrieve published policy rates and the exact fee basis from the provider's schedule; compute pair-by-pair carry net of fee; read L18's cost section against retail spreads.

---
## Stream E — Intraday index momentum economics
**Arithmetic (gross edge from L23; costs S; index level assumed 6,500 [A]).**
| Quantity | Value |
|---|---|
| Published sign-timing edge, S&P 500 ETF 1993–2013 | 6.67% a year, about 2.65 bp a day over 252 days |
| In index points at 6,500 | about 1.72 points a day |
| IG US 500 CFD minimum spread [S] | 0.4–0.5 points ≈ 0.6–0.8 bp |
| Cost-to-edge ratio at minimum spread | about 0.3 |
| **Break-even spread** (edge fully absorbed) | **about 1.7 points, 3–4 times the quoted minimum** |
Overnight financing does not apply (30-minute hold); no admin fee applies on a same-day position [B, verify]. The effect is linked to option market-maker gamma hedging (L24, 60+ futures, 1974–2020), giving an observable state variable.
**Cautions.** The minimum spread is a floor, not a typical figure; spreads widen near the close and on volatile days, which are precisely the days where the effect is strongest [I]. Persistence after 2013 is **unverified**. L38's unlevered rule (a different strategy) had Sharpe 0.61 and slightly lagged passive SPY over 2007–2024, which tempers rather than supports expectations.
**Finding.** On minimum spreads the published gross edge is not obviously consumed, so the desk arithmetic does **not** kill R20; the decisive missing facts are (i) post-2013 persistence and (ii) the realised spread distribution in the final half-hour. **Status: open (FEASIBILITY).** Precise question: *after 2013, is the first-half-hour/last-half-hour effect still present, and does its edge exceed the realised retail spread in the last 30 minutes?* Answering needs minute data (paid) or prospective spread measurement; a D6 business case is warranted only if this arithmetic is judged sufficient.

---
## Stream F — Crypto
**Rules (V, official FCA pages, retrieved 2026-12-06):** retail access to crypto exchange-traded notes opened on 8 October 2025 for ETNs listed on a UK recognised investment exchange; they are restricted mass-market investments with appropriateness tests and no FSCS cover; **the ban on retail crypto derivatives remains**. A 2026 handbook notice lets certain authorised funds hold such ETNs up to 10% of scheme property from 28 September 2026.
**Evidence.** Cross-sectional factors (L31: 1,707 coins, 2014–2018; L37: 3,000+ coins, 2015–2022, authors report cost survival and persistence in liquid coins) and Bitcoin momentum (L30). All samples are short and contain one or two boom–bust cycles; small illiquid coins drive cross-sectional counts; shorting and many-coin portfolios are not available to a UK retail account.
**Finding.** The strategies the literature supports (long-short cross-sectional) are not accessible to a UK retail participant; a long/flat Bitcoin trend rule through an ETN is accessible in principle but untested here and subject to unverified ETN fees. **Status: open at literature level; implementation row R52.** Precise question: *does a long/flat time-series trend rule on Bitcoin, implemented through a UK-listed ETN with its fees and spreads, beat buy-and-hold on drawdown and net return across cycles after 2018?* Next: list UK-listed crypto ETNs, fees and wrapper eligibility.

---
## Stream G — Volatility and derivatives
* **Variance risk premium via covered calls (L32):** BXM excess return 4.4%, Sharpe 0.33 versus 0.29 for the S&P 500, 1986–2013; the 0.04 difference has no stated standard error; the strategy is long equity plus short volatility. Index-level evidence; **UK retail options access, costs and tax are unverified.**
* **Long VIX exchange-traded products (L33):** poor economic value; **rejected on cost** and preserved.
* **Volatility-managed portfolios (L36):** contrary evidence; CONTESTED.
**Finding.** No retail-ready net edge is evidenced. Precise questions: *can a UK retail account earn the variance risk premium after option costs and tax without a tail-loss profile worse than the equity risk it replaces?* and *do volatility-managed portfolios beat unmanaged ones in a UK ETF implementation once instability is controlled?* Next: verify retail options access and tax; read Moreira–Muir.

---
## Stream I — Observer V3 evidence requirements (documentation only; no implementation)
Coordination: the Observer architecture is the subject of an independent assessment that I have not seen; `ALPHA_OBSERVER_INTERFACE_REQUIREMENTS.md` (Gate F) already defines an FX signal/outcome record, with every Observer capability marked UNKNOWN. This section adds what **non-FX, portfolio-level and economic** research would need; nothing is assumed about what Observer supports.

| Layer | Purpose | Evidence required (Alpha-driven) | Needed by |
|---|---|---|---|
| **Portfolio tracking** | Compare realised with simulated portfolio value | Daily holdings and cash, NAV, cash flows, benchmark series (matched passive, reference), fees charged, FX rate used, corporate actions | R02 shadow tracking |
| **Trade lifecycle measurement** | Decision-to-fill friction | Decision instant and price, order instant, fill instant and price, partial fills, rejections, delay in minutes or days | R02, R20 |
| **Raw market observation** | Cost environment independent of any trade | Timestamped bid/ask snapshots at fixed times (including the final half-hour), spread distribution by time of day, financing-rate schedule, instrument list changes | R20, FX carry |
| **Execution evidence** | Verify what really happened | Broker confirmations or contract notes, platform fee statements, tax vouchers, wrapper/eligibility confirmations | all live or shadow-live work |
| **Research-specific measurements** | Strategy-defined outcomes | R02: monthly signal log with input digests, implementation shortfall against the simulated overlay, tracking error against the shadow matched passive. R20: first-half and last-half-hour returns, closing-window spread. Carry: financing statement per position | per register row |

**Principles.** Observation and measurement are separate from strategy code; every record carries the specification hash; prospective evidence checks *implementation and cost*, and adds only limited economic information. Whether Observer V3 supports each layer is UNKNOWN until its measurement contract is supplied.

---
## D6 business-case template (for any paid data or futures access; none proposed today)
| Field | Content |
|---|---|
| Exact research requirement | Which question, which series, which minimum experiment |
| Free alternatives considered | What was checked and why insufficient |
| Data quality and licence | Point-in-time properties; permitted use; retention and derived-data terms; redistribution |
| One-off and recurring costs | Quoted price with date and conflicts shown |
| Expected research value | Which register row and gate decision it can change; probability it changes it [A] |
| Minimum experiment enabled | Smallest paid purchase that answers the question |
| Decision criteria | Pre-stated: what result would stop spend |
| Approval | Explicit management approval before any purchase or account opening |

---
## Prioritised next research actions
1. **R02: management review of the specification and data-readiness report** (decisions in §10 of the specification and §6 of the readiness report). Nothing proceeds without it.
2. **Stream D:** retrieve published policy rates and the provider fee basis; compute net carry by pair (no data purchase).
3. **Stream A:** author-version full text of L04 (decides how seriously the trend literature's statistical base is taken); Moreira–Muir; post-2018 crypto replication; calendar-anomaly data-snooping literature.
4. **Stream E:** decide whether post-2013 persistence evidence justifies a D6 case for minute data, or whether to collect closing-window spreads prospectively.
5. **Stream F:** list UK crypto ETNs, fees and wrapper eligibility.
6. **Stream G:** verify retail options access and tax; read the pro side of volatility management.
7. **Stream C:** keep to documentation of retail routes until R02 or another result justifies futures data.
8. **Specialist review requests** (legal/tax): data licences where none is stated; whether any pathway-B product is regulated; tax treatment of CFD, spread-bet and futures gains; ISA/SIPP instrument eligibility.
9. **Capital (D5):** management to state which capital scenarios and wrappers are of interest; the matrix holds only arithmetic and verified tax facts.

## Limits
Prices are indicative and conflict between sources; several UK retail facts (CFD tax treatment, ISA/SIPP eligibility of derivatives, platform fee schedules, current policy rates) are not verified. The break-even spread uses an assumed index level and an unverified minimum-spread quote. No effect described here has been tested by me.
