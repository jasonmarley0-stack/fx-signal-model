# Signal IQ — Global Financial Research Universe (WP29)

Desk research only (2026-12-06). Companion files: `ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md` (the evidence, entries L01–L34), `ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv` (46 opportunities, R01–R46), `ALPHA_MULTI_ASSET_FEASIBILITY_MATRIX.csv` (18 rows with arithmetic), `ALPHA_PRIORITISED_RESEARCH_ROADMAP.md`. This document is a **map of the opportunity landscape**, not a list of trading rules. No strategy is specified and nothing was backtested.

Relation to the earlier Strategic Review (commit `c0ee869`): its WP29–WP31 documents remain valid. This mandate widens the scope to crypto, derivatives and volatility, and cross-asset relationships, adds seven research areas (microstructure, liquidity, positioning, macro, announcements, sentiment, seasonality) and raises the reading standard from abstracts to full text where open copies exist.

## 1. What the landscape looks like in one page
1. **Most documented effects fall into three types.**
   * *Portfolio-level premia* at monthly horizons (trend, carry, value, momentum across markets). Long evidence, diversified, cheap to implement in principle, **but statistically unprovable prospectively** (an information ratio of 0.3 needs about 70 years of monthly data for 80% power), and several have weakened since publication.
   * *Mechanism-linked intraday or event effects* (intraday index momentum, announcement drifts, fixing flows). Testable, but cost-sensitive and prone to decay (the pre-FOMC drift has reportedly disappeared on some definitions).
   * *Liquidity-provision rewards* (short-term reversal, dealer fixing profits, VIX-roll, pairs). The profit accrues to whoever supplies liquidity; a retail trader who demands liquidity is on the other side.
2. **Frequency and provability trade off.** High-frequency effects can reach 500 effective trades quickly but the spread consumes the edge. Monthly effects are cheap but cannot be proven in any horizon management would accept. Qualification therefore has to combine long history, mechanism and pre-registered replication (see `ALPHA_COMMERCIAL_ARCHITECTURE_COMPARISON.md` §4).
3. **Replication evidence is mixed in a useful way.** Replicating 447 equity anomalies with microcaps alleviated, 64% fail at the 5% level (Hou–Xue–Zhang); a different replication reproduces 98% of the 161 predictors that were clearly significant originally (Chen–Zimmermann). They answer different questions (strict large-cap design versus original-claim replication). The common ground is that effects decay after publication but rarely vanish and are most fragile where costs bite.
4. **No opportunity reaches the top evidence grade (E4).** The best-evidenced items are trend (E3 for existence, gross), FX carry and currency momentum (E3, gross), intraday index momentum (E3, gross), and the FOMC drift (E2, decayed). For none did I find net-of-cost evidence for a UK retail implementer.
5. **A large part of the universe is unverified.** Eighteen of the 46 register rows are E1 (mostly background knowledge I did not retrieve this session). They are research tasks for the literature stage, not conclusions.

## 2. Scales and vocabularies (used in the register and roadmap)
**Evidence grade (for the stated effect, or for the negative finding in rejected rows).**
| Grade | Meaning |
|---|---|
| E0 | None, speculative, or tested and not established in our own work |
| E1 | Single study, abstract-level, background knowledge only, or authors with a commercial interest and no independent confirmation |
| E2 | More than one study but limited in markets or period, gross only, or contested replication |
| E3 | Multi-market, multi-period, replicated; net-of-cost evidence still missing or mixed |
| E4 | E3 plus post-publication persistence plus positive net-of-cost evidence for a realistic implementer |

**Economic rationale:** Strong (identified mechanism with observable state variable) / Moderate (plausible mechanism, partly tested) / Weak (statistical regularity or theory only) / None.
**Commercial value:** potential after-cost contribution and scalability if the effect is real and implementable; a judgement [A], always shown with its caveat.
**Status vocabulary:** PRIORITY-GATE, FEASIBILITY, WATCH, INCONCLUSIVE, STATE-VARIABLE (conditioning, not a strategy), ENGINEERING-ENABLER, CONTROL, UNVERIFIED-BACKGROUND (needs literature stage), DECAYED, UNSUPPORTED-FOR-RETAIL, REJECTED-ON-COST / -RISK / -FEASIBILITY, CLOSED-FX-UNIVERSE, MERGED-INTO-R01. **Nothing is deleted;** a status change is recorded by editing the row's status and next step in a new commit.
**Verification tags:** FT, FT-a, AB, S, B, A, I as defined in the library.

## 3. Coverage map: research area × market (register IDs; "–" = nothing reviewed)
| Research area | FX | Equity indices | Single equities | Crypto | Metals | Energy | Agri | Bonds/rates | Vol/derivs | Cross-asset |
|---|---|---|---|---|---|---|---|---|---|---|
| Momentum / trend | R06 R08 | R03 | R13 | R35 R36 | R01 | R04 | R04 | R05 | – | R01 R02 R45 |
| Mean reversion | R18 R19 | – | R16 R17 | – | – | – | – | – | – | – |
| Microstructure | R21 R22 R23 R24 | R20 | R16 | R37 | – | – | – | – | – | – |
| Liquidity / volatility | – | R25 | R16 | – | – | – | – | – | R38 R39 R40 R41 | R25 R41 |
| Cross-asset relationships | – | – | – | – | – | – | – | – | – | R09 R12 R44 |
| Relative strength | R08 | (matrix EQ2) | R13 R14 | R35 | – | – | – | – | – | R12 R45 |
| Capital flows / positioning | R22 R32 | – | – | – | – | R31 | R31 | – | – | R31 |
| Macro conditions | R19 R27 | R28 | – | – | – | – | – | R28 | – | R28 |
| Economic announcements | R27 | R26 | – | – | – | – | – | R27 | – | – |
| Sentiment | – | R33 | R33 | R34 R36 | – | – | – | – | – | R34 |
| Seasonality | – | R29 R30 | R29 | – | – | (L27 commodity, n/r) | (L27, n/r) | – | – | R29 |
| Risk premia | R07 | R42 | R13 R14 R15 | R35 | – | R10 | – | R11 | R38 | R09 R12 |
| Systematic allocation | – | – | – | – | – | – | – | – | – | R02 R42–R46 |
| Structural inefficiencies | R21 | – | R13 R17 | R37 | – | – | – | – | R39 | – |

The blank cells are where the universe has not been investigated, not where nothing exists.

## 4. Research areas
### 4.1 Momentum and trend persistence
Multi-asset time-series momentum has a long evidence base (L01–L03: 58 futures, 1985–2009 gross Sharpe above one for the diversified portfolio; a simulated net Sharpe of 0.77 over 134 years; a t-statistic of about 5 since 1960) and one serious statistical challenge (L04: pooled t-statistic below bootstrap critical values, performance similar to a sample-mean strategy). Fund-level net-of-fee excess returns were statistically zero over 1994–2012 and recent decades were weak [S]. *Mechanism:* under-reaction, risk transfer. *Retail:* futures or CFD; low-turnover ETF versions are simpler and less proven (R02). *Verdict:* the best-supported **existence** claim in the library; the net, retail and statistical claims remain open.
### 4.2 Mean reversion
Evidence is weakest where retail-accessible. Equity short-term reversal is a liquidity-provision reward whose expected return rises with the VIX (L16); pairs trading decayed to modest net returns (L17); FX mean-reversion hypotheses in our own universe were not established. Long-run FX value is background-only (R19).
### 4.3 Market microstructure
FX fixing flows are a dealer liquidity premium; the demander's cost-adjusted returns are significantly negative (L21). The only microstructure effect with a retail-accessible instrument and a measurable mechanism is intraday index momentum (L23, L24), tied to option market-maker gamma hedging, gross of retail costs.
### 4.4 Liquidity and volatility
Liquidity and volatility act mainly as **state variables** (L16): risk premia vary with stress, which matters for robustness testing and for sizing. Derivatives: the variance risk premium is a risk transformation (L32); long VIX products have poor economic value (L33).
### 4.5 Cross-asset relationships
Value and momentum, and carry, share common factor structures across asset classes (L08, L09; abstract only). The cross-asset layer is also where portfolio diversification arises (effective independent bets rise from about 1.2–2.5 within an asset class to 3.8–8.7 across 60 markets under the assumed correlations [A]).
### 4.6 Relative strength
Cross-sectional momentum exists in stocks (but small-cap sensitive, L11), in currencies (gross; costs significant, L18) and in crypto (L31, short sample). Retail implementation is easiest in country and factor ETFs.
### 4.7 Capital flows and positioning
Open interest growth predicts commodity returns and, less strongly, bond, currency and stock returns (L28). CFTC positioning and FX flow studies are background-only here.
### 4.8 Macroeconomic conditions
Macro-regime allocation and PPP-type FX value are plausible but unverified (R19, R28); revision and vintage issues make point-in-time data a prerequisite.
### 4.9 Economic announcements
The pre-FOMC drift (49 bp in the 24 hours before announcements since 1994; L25) has reportedly disappeared after 2015 on some definitions (L26). FX and rates announcement studies are background-only (R27) and need point-in-time consensus data.
### 4.10 Market sentiment
Sentiment is a conditioning variable for hard-to-arbitrage stocks (L29); attention proxies predicted Bitcoin returns in a short sample (L30). No retail-ready rule.
### 4.11 Seasonality and calendar effects
Same-calendar-month seasonality earns 13% a year in long/short stock portfolios, 1963–2011 (L27), and appears in indices and commodities (not extracted). Calendar anomalies in indices are background-only and carry heavy multiple-testing risk (R30).
### 4.12 Risk premia
Carry in FX (L19, L20), commodities, bonds and across assets (L09); the variance risk premium (L32). Premia compensate for bearing risk, which means drawdown and tail losses, and the evidence is typically gross.
### 4.13 Systematic portfolio allocation
Estimation error means optimised portfolios rarely beat 1/N out of sample (L34). The sensible null for allocation research is therefore a passive diversified core, with trend filters as the one documented tactical overlay (R02).
### 4.14 Structural inefficiencies
Documented structural features (fixing flows, hedging demand, liquidity provision) mostly create rewards for specific participants; whether a UK retail trader can earn them is the question the register's *uk_retail_route* and *transaction_costs* columns track.

## 5. UK retail landscape (instrument and regulatory facts)
| Fact | Basis |
|---|---|
| FCA leverage limits for retail CFDs by volatility tier, 50% margin close-out, negative-balance protection (PS19/18, from August 2019) | [V earlier session] |
| About 80% of retail CFD accounts lose money (FCA statements) | [V earlier session] |
| US-listed ETFs are generally unavailable to UK retail without a PRIIPs KID; UCITS ETFs are the route | [V earlier session] |
| FCA lifted the retail ban on crypto exchange-traded notes on 8 October 2025 for ETNs listed on UK recognised investment exchanges, with appropriateness testing and risk warnings; the ban on retail crypto derivatives remains | [S] FCA press release via search; confirm on the FCA site |
| CFD overnight financing is the benchmark plus an admin fee (an IG UK worked example uses 3.4%); futures carry no overnight funding | [S] |
| Micro index futures cost about USD 0.35 exchange fee; E-mini all-in about USD 2.25 a contract | [S] |
| Options access, tax treatment, wrapper rules, whether signals can be supplied to others under the FCA perimeter | [B]/[A] not verified; **legal and tax advice needed** |

## 6. Limits
* Coverage is a desk review: about 20 of the 34 library entries were read at the FT or FT-a level (targeted passages, not cover to cover), the rest at abstract or summary level, and many register rows rest on background knowledge that I flag as unverified.
* Paywalled journal versions were not read; working-paper numbers may differ.
* "Commercial value" and "research complexity" are my judgements.
* Effective-independent-bet and trade-count arithmetic uses assumed correlations and design effects (ranges), not estimates from data.
* The universe omits several areas I could not review in this assignment: private-market and real-asset returns, structured products, insurance-linked or credit strategies, machine-learning return forecasts, and alternative-data vendors. They are open for later additions, not rejected.
