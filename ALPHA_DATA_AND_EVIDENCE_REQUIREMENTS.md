# Project Alpha — Data and Evidence Requirements (WP32/WP33 support)

Desk document (2026-12-06). It states what each research stream would need **before** any data is acquired or any test is run, so management can authorise acquisitions deliberately. **No data has been acquired, no provider contacted, nothing purchased.** Costs and licences are indicative and, where sources conflicted, both values are shown. Verification tags as in `ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md`.

## 1. Evidence standards by stage
| Stage (roadmap) | What counts as evidence | What does not |
|---|---|---|
| 1 Literature | Primary full text read; sample, effect, cost treatment and replication recorded; contrary studies included | Abstracts, blogs and vendor material as proof |
| 2 Identification | Register row with grade, mechanism, retail route | A rule or parameter set |
| 3 Data feasibility | Named series, history length, licence terms, cost, point-in-time properties, quality checks designed | A downloaded dataset |
| 4 Specification | Pre-registered, hashed spec; trial count declared; held-out segments defined; stop criteria | Anything chosen after seeing results |
| 5 Historical research | Pre-registered tests on non-held-out data; absolute and benchmark-relative results; intervals, ESS, power | Reported best variants |
| 6 Economic feasibility | Net of retail costs, financing, tax wrapper; cost doubled; capital and capacity | Gross results |
| 7 Independent validation | Held-out period or markets; separate re-implementation reproduces results | The same code on the same data |
| 8 Prospective evidence | Shadow or small-live tracking, costs and operations versus simulation (implementation verification) | Proof of the edge |
| 9 Product | Stage 7 passed, stage 8 consistent, legal perimeter and tax reviewed | n/a |

**Segment taxonomy for historical series.** For anything published, the data splits into *in-literature* (the period the original authors used), *post-publication* (after the paper) and *reserved* (never touched). Post-publication data is the real out-of-sample test. For a rule fixed from the literature (R02) the post-publication segment should be the held-out one, and it is touched once.

**Integrity rules (reused from Project Alpha).** Frozen protocol and spec hash before the first look; trial ledger programme-wide; access guard on held-out segments with negative tests; deterministic manifests; raw-file hashes; no look-ahead (total-return versus price-return, vintages, delistings); every splice documented; every series with a licence-ledger entry.

## 2. Data requirements by opportunity (priority and watch rows)
| Register ID | Series needed | History | Frequency | Source candidates | Licence and cost evidence | Point-in-time and quality issues |
|---|---|---|---|---|---|---|
| **R02** trend filter on passive core | Total returns: US equities, foreign equities, bonds, real estate, commodities; cash/T-bill; UCITS ETF proxies for the benchmark | 1973–present minimum (Faber: asset classes 1973–2012; U.S. equity back to 1900) | Monthly | Academic and index sources (e.g. Kenneth French's library is referenced in the crypto papers I read; Shiller, FRED and index-provider monthly series are [B] not verified); UCITS ETF histories from vendors | Free sources usually carry personal-use or attribution terms [S]; licence ledger required; budget £0–£300 [A] | Total versus price return; currency (GBP-hedged versus USD); real-estate and commodity series differ by provider; ETF launch dates 2008–2012 [B] |
| **R42** benchmark | Global equity and hedged aggregate bond UCITS ETF or index proxies; fee schedule | Index 1990s–present | Monthly | As above | Ongoing charge 0.08%–0.22% across sources (conflicting) [S] | Fund launch dates; proxy splicing |
| **R01** multi-asset futures trend | Continuous futures for 20–60 markets with roll rules and contract specifications | 1980s–present | Daily | Norgate (about 100 futures markets from about 1980) [S]; Databento [S]; AQR monthly TSMOM factors (free, 1985–2009 original and updated file) [V earlier] | Norgate USD 270/yr in one listing vs USD 30/month in another [S]; Databento from USD 0.50/GB (vendor) vs about USD 2/GB (third party) [S], licence for retained historical use unclear | Roll conventions, back-adjustment, delistings, currency of contracts |
| **R07/R08** FX carry and currency momentum | G10 spot, forwards or deposit rates | 1990s–present | Daily/monthly | Central-bank rates and spot histories (free) | Free-low cost [A]; our store holds only seven USD pairs | Forward points versus deposit-rate proxies; **retail CFD financing schedule** (the decisive cost input) |
| **R20** intraday index momentum | Intraday index or ETF prices; session calendars; retail CFD spread schedule | 10+ years | Minute | Paid vendors [B] | Unknown | Auction times, half-days, early closes; spread varies by time |
| **R35/R36** crypto | Exchange prices including delisted coins; ETN prices | 2014–present | Daily/weekly | Exchange APIs and aggregators [B] | Terms unverified | Survivorship, wash trading, fragmented venues |
| **R38/R41** volatility | Option prices or VIX futures; realised volatility | 1990–present | Daily/monthly | Paid [B] | Unknown | Quote quality; roll definitions |
| **R26/R27** announcements | Event calendars, consensus forecasts, tick data | 1990s–present | Tick | Paid [B] | Unknown | Point-in-time consensus, release timestamps |

## 3. Minimal acquisition requests, in the order I would ask for them (none authorised yet)
1. **R02 gate data (free, after licence check):** monthly total-return series listed above. Cost £0–£300 [A]. Needs authorisation because it is data acquisition.
2. **Nothing else.** R01, R07, R20 and others should first pass desk arithmetic and literature checks that need no data (see the roadmap). Paid acquisition is requested only if one of them clears Stage 3.

## 4. Evidence-class requirements for portfolio-level claims
(Proposed; replaces nothing; for management review.)
* **Prior evidence:** published multi-market, multi-decade study with an economic rationale that includes failure conditions.
* **Pre-registered replication:** rule fixed from the literature before data access; trials counted programme-wide; held-out post-publication segment touched once; benchmark-relative and absolute results; intervals, ESS (in months), years-for-power at the observed effect.
* **Implementation verification:** at least 12 months of shadow or small-live tracking comparing realised with simulated returns, costs and operations.
* **Robustness set:** leave-one-asset-class-out; leave-one-episode-out (2008, 2020, 2022); cost doubling; one-month delay; rule-neighbourhood stability.

## 5. Limits
Source names marked [B] come from memory and were not checked this session. I did not verify provider terms for retained or derived data, the availability of any series back to the stated start dates, or current prices.
