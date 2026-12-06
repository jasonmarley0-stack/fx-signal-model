"""WP35: register revision 3 and library update (management directive D4/D5, 2026-12-06). Desk research only.
Loads the live register and change log, edits rows in place, appends new rows and change-log entries, and applies library corrections.
Idempotent: refuses to run twice (R53 present). Run from the repo root: .venv/bin/python alpha_phase0a/lab/tools/wp35_register_rev3.py"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TODAY = "2026-12-06"
REG = ROOT / "ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv"
LOG = ROOT / "ALPHA_REGISTER_CHANGE_LOG.csv"
LIB = ROOT / "ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md"

rows = list(csv.DictReader(open(REG, newline="")))
cols = list(rows[0].keys())
if any(r["id"] == "R53" for r in rows):
    sys.exit("already applied")
log = list(csv.DictReader(open(LOG, newline="")))
logcols = list(log[0].keys())
by = {r["id"]: r for r in rows}


def change(rid, field, new, reason, source):
    old = by[rid][field]
    by[rid][field] = new
    by[rid]["last_reviewed"] = TODAY
    log.append({"date": TODAY, "id": rid, "field": field, "old": old, "new": new, "reason": reason, "source": source})


D4 = "management D4 priority elevation"
# ---- R20
change("R20", "status", "FEASIBILITY-PRIORITY", D4, "directive D4")
change("R20", "evidence_basis", "FT: L23 (11 ETFs, 1993-2013, gross and net of ETF spread); FT-a: L40 (16 developed markets, 2005-2017); FT: L24 (60+ futures, 1974-2020, different predictor, costs not considered)", "papers retrieved and read", "L23 L24 L40")
change("R20", "transaction_costs", "Gao: after decimalisation first-half-hour sign strategy falls from about 6.93% to 4.46% a year net of the 15:30 ask/bid (ETF spread about 1.2bp after 2005; no closing-auction spread). Retail CFD: IG average spread 0.4 points on US 500 = 0.54bp of level (cost-to-edge 0.20 at the full edge); financing and slippage untested", "Gao section 5.2 read; IG spreads 8 Sep 2026", "L23; ALPHA_R20_FEASIBILITY_ARITHMETIC.csv")
change("R20", "persistence", "Original overnight-inclusive rule: post-2017 n/r. Direction replicated in 12 of 16 developed markets to 2017 (L40); related last-30-minute predictor present 1974-1999 and 2000-2020 in futures (L24)", "replications read", "L24 L40")
change("R20", "statistical_feasibility", "Daily decisions; highly correlated markets. Scenario (rho 0.1-0.3, six markets): 2.4-4.0 effective markets; 80% power needs 17-29 years at net Sharpe 0.3, 6-10 years at 0.5 [A]. Gross-effect test over 13 post-publication years detects a halved edge about 62% of the time; a net halved-edge test about 31%", "D4 effective sample size request", "ALPHA_R20_EFFECTIVE_SAMPLE_SCENARIOS.csv; R20 review section 4")
change("R20", "next_step", "Management decision on the Stage 0 protocol and a named Stage 1 data purchase (SPY or ES five-timestamp bars)", "D4 business case delivered", "ALPHA_R20_DATA_AND_EXECUTION_BUSINESS_CASE.md")
change("R20", "next_research_action", "Stage 0 protocol, then Stage 1 persistence study of the gross effect on 1993-2013 reproduction and 2014-2022; Stage 3 quote data only on success", "D4", "ALPHA_R20_DATA_AND_EXECUTION_BUSINESS_CASE.md")
change("R20", "library_refs", "L23 L24 L38 L40", "L40 added", "L40")
change("R20", "grade_history", by["R20"]["grade_history"] + "; 2026-12-06 v3 E3 retained, status FEASIBILITY -> FEASIBILITY-PRIORITY (D4); net-of-cost evidence found", "grade history", "L23")
# ---- R41
change("R41", "evidence_basis", "FT-a: L36 (contrary) and L41 (Moreira-Muir 2017, pro; abstract and introduction read)", "pro side retrieved", "L41")
change("R41", "positive_evidence_strength", "Moderate", "L41: market alpha 4.9% a year, appraisal ratio 0.33, 25% Sharpe increase, 1926-2015, in-sample spanning regressions", "L41")
change("R41", "library_refs", "L36 L41", "L41 added", "L41")
change("R41", "next_research_action", "Reconcile L36 (real-time versions do not systematically beat unmanaged) with L41 (in-sample alphas); check whether Moreira-Muir's real-time version survives costs in P_US-type assets", "pro side read", "L36 L41")
change("R41", "grade_history", by["R41"]["grade_history"] + "; 2026-12-06 v3 E2 retained: pro side read at FT-a level, contrast remains", "grade history", "L41")
# ---- R52
change("R52", "opportunity", "UK retail access to crypto exposure through FCA-permitted exchange-traded notes (ETN route only; direct spot is R53)", "management D5 correction of the 'ETN-only' assumption", "directive D5")
change("R52", "uk_retail_route", "ETNs on UK recognised exchanges; derivatives still banned; direct spot is a separate route (R53)", "D5 correction", "L39")

NEW = {
 "R53": dict(area="Implementation", opportunity="UK retail access to crypto exposure through direct spot holdings with FCA-registered firms",
  markets_instruments="Spot BTC and other cryptoassets at FCA-registered or authorised firms", mechanism="Access route, not an edge",
  evidence_grade="E2 (rules partly verified)", evidence_basis="S: FCA promotions-regime statements via search results (in force 8 Oct 2023; cooling-off, appropriateness, categorisation); regime timeline S; venue terms not read",
  economic_rationale="", commercial_value="Enabler for R35/R36", data_availability="Public product data",
  statistical_feasibility="", transaction_costs="Exchange fees and spreads not verified", execution_requirements="Registered firm onboarding; appropriateness test; 24-hour first-time cooling-off",
  risk_characteristics="No FSCS cover; custody and venue risk; high volatility", research_complexity="Low", scalability="Moderate",
  uk_retail_route="Registered exchanges and apps; no shorting or derivatives; ISA eligibility not established", persistence="Regime commences 25 Oct 2027; gateway opened 30 Sep 2026 [S]",
  status="ENGINEERING-ENABLER", roadmap_stage_reached="2", next_step="Verify one FCA-registered venue's fees, coin list, withdrawal terms, and the tax position (annual exempt amount) before any crypto study",
  library_refs="L39", positive_evidence_strength="Moderate", negative_evidence_strength="", uncertainty_class="INSUFFICIENT-EVIDENCE", commercial_implementation_feasibility="Plausible",
  implementer_class_of_evidence="Retail spot holders (rules)", source_provenance="library: L39; basis: S search results", verification_status="ABSTRACT-ONLY",
  grade_history="2026-12-06 v3 initial E2", precise_empirical_question="For a UK retail account, which FCA-registered venues offer spot BTC/ETH, at what spread and fee, and what is the net cost of a long/flat trend implementation relative to the ETN route?",
  next_research_action="Stream F desk step (venue fee schedule; ETN fees; tax)"),
 "R54": dict(area="Intraday", opportunity="Intraday momentum, European index sub-opportunity (Germany 40, FTSE 100)",
  markets_instruments="DAX and FTSE 100 index CFDs / futures", mechanism="As R20; plus US-leads-Europe cross-market predictability (L40)",
  evidence_grade="E2", evidence_basis="FT-a: L40 (12 of 16 markets with positive predictive slope, 2005-2017); arithmetic: cost-to-edge Germany 40 0.21, FTSE 100 0.35",
  economic_rationale="Moderate", commercial_value="Medium", data_availability="Paid intraday data; index CFD prices at venue",
  statistical_feasibility="Correlated with US effect (US first half-hour predicts others); effective independent markets small [A]", transaction_costs="IG average spread 1.4 points (Germany 40), 1.0 (FTSE 100); last half-hour spread unknown",
  execution_requirements="Entry about 16:00 London, exit at the 16:30 close", risk_characteristics="Event days; same decay risk as R20", research_complexity="Medium", scalability="Medium",
  uk_retail_route="Index CFD/spread bet", persistence="Post-2017 n/r", status="WATCH", roadmap_stage_reached="2", next_step="Stage 2 of the R20 plan, only if Stage 1 passes",
  library_refs="L40", positive_evidence_strength="Moderate", negative_evidence_strength="Weak", uncertainty_class="INSUFFICIENT-EVIDENCE", commercial_implementation_feasibility="Plausible",
  implementer_class_of_evidence="Academic (gross)", source_provenance="library: L40; arithmetic CSV", verification_status="FULL-TEXT-ABSTRACT-ONLY",
  grade_history="2026-12-06 v3 initial E2", precise_empirical_question="Does the first-half-hour effect persist in European indices after 2017 and independently of the US?", next_research_action="Await R20 Stage 1"),
 "R55": dict(area="Intraday", opportunity="Intraday momentum, Asia-Pacific index sub-opportunity (Japan 225, Australia 200; HS50 excluded on cost)",
  markets_instruments="Nikkei 225, ASX 200, Hang Seng index CFDs / futures", mechanism="As R20",
  evidence_grade="E2", evidence_basis="FT-a: L40 (16 developed markets incl. Asia-Pacific); AB: APAC 2023 paper (abstract only; not retrieved); arithmetic: cost-to-edge Japan 225 0.44, Australia 200 0.42, HS50 1.33",
  economic_rationale="Moderate", commercial_value="Low-Medium", data_availability="Paid intraday data; Dukascopy free CFD ticks (terms unverified)",
  statistical_feasibility="Net economics need most of the edge to persist (50% edge: Sharpe 0.07-0.09)", transaction_costs="IG average spreads 7.0 points (Japan 225), 1.0 (Australia 200), 8.0 (HS50)",
  execution_requirements="Local close times; session labels unclear on the spread pages", risk_characteristics="Same decay risk; wider spreads", research_complexity="Medium", scalability="Low-Medium",
  uk_retail_route="Index CFD/spread bet", persistence="Post-2017 n/r", status="WATCH", roadmap_stage_reached="2", next_step="Stage 2 of the R20 plan only if Stage 1 passes and the net edge at the measured spread is positive",
  library_refs="L40", positive_evidence_strength="Weak", negative_evidence_strength="Moderate", uncertainty_class="INSUFFICIENT-EVIDENCE", commercial_implementation_feasibility="Uncertain",
  implementer_class_of_evidence="Academic (gross)", source_provenance="library: L40; arithmetic CSV", verification_status="ABSTRACT-ONLY",
  grade_history="2026-12-06 v3 initial E2", precise_empirical_question="After costs, does any Asia-Pacific index retain a positive net edge, and does the APAC 2023 paper's evidence agree with L40?", next_research_action="Await R20 Stage 1; obtain the APAC paper"),
}
for rid, d in NEW.items():
    row = {c: "" for c in cols}
    row.update(d)
    row["id"] = rid
    row["first_registered"] = TODAY + " (this commit)"
    row["last_reviewed"] = TODAY
    rows.append(row)
    log.append({"date": TODAY, "id": rid, "field": "NEW ROW", "old": "", "new": d["opportunity"], "reason": "directive D4/D5 (R20 sub-opportunities; crypto spot route)", "source": d["library_refs"]})

with open(REG, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
with open(LOG, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=logcols)
    w.writeheader()
    w.writerows(log)

# ---------------- library
t = LIB.read_text()


def rep(old, new):
    global t
    assert old in t, old[:60]
    t = t.replace(old, new, 1)


rep("* **Costs.** The authors state that the economic gain remains significant after accounting for transaction costs; magnitude n/r. Retail CFD costs not tested.",
    "* **Costs.** (Corrected 2026-12-06: magnitude found.) After decimalisation (from July 2001) and using the TAQ ask (bid) at 15:30 with no spread at the closing print, the first-half-hour timing strategy falls from about 6.93% to 4.46% a year (2.47 points lower; standard deviation about 6.1%); the combined predictor falls by 1.22 points to 4.30%; the proportional ETF spread stabilised near 1.2bp after 2005. No commission, impact or financing. Retail CFD costs not tested.")
rep("* **Persistence.** Post-2013 n/r.\n* **Data.** Intraday ETF or futures data (paid).",
    "* **Persistence.** Post-2013 n/r in this paper; L40 extends the direction to 2017. The r12 predictor largely comes from the 2007-09 crisis; the r1 predictor is significant with or without it.\n* **Data.** Intraday ETF or futures data (paid).")
rep("* **Implication.** Crypto exposure for a UK retail account is limited to permitted ETNs; crypto CFDs, spread bets and futures are not available. This constrains R35/R36 strategies that need shorting or leverage.",
    "* **Implication (corrected 2026-12-06).** The ETN route is one of two retail routes: direct spot holdings with FCA-registered firms (under the promotions regime in force since 8 October 2023) also exist and are tracked as R53. Crypto CFDs, spread bets and futures remain unavailable to retail. The absence of shorting and derivatives, not a lack of access, constrains R35/R36 strategies that need shorting or leverage.")

entries = """
### L40 — Intraday time-series momentum: global evidence and links to market characteristics (Li, Sakkas, Urquhart; accepted version retrieved 2026-12-06) [FT-a]
* **Question.** Does the first-half-hour return predict the last half-hour return outside the US?
* **Markets/period.** 16 MSCI developed-market indices, 5 October 2005 to 29 December 2017.
* **Effect.** Positive predictive slope in 12 of 16 markets; positive alphas in 10 of 16 (2.66% a year UK to 7.45% Norway versus always-long); Sharpe above buy-and-hold in 14 of 16 and above always-long in 8 of 16, often not significant; out-of-sample R² positive in only 5 of 16 though the Clark-West test rejects in 10; the US first half-hour predicts other markets; limited global but stronger regional commonality.
* **Costs.** Not the paper's focus; n/r.
* **Replication.** Replicates direction and significance in most markets; not a re-test of the US numbers after 2013.
* **Persistence.** Sample ends 2017.
* **Limits.** Abstract, introduction and results passages read; markets are non-synchronised; commonality means markets are not independent bets (effective sample size in `ALPHA_R20_EFFECTIVE_SAMPLE_SCENARIOS.csv` uses assumed correlations).

### L41 — Volatility-managed portfolios (Moreira, Muir, *Journal of Finance* 2017) [FT-a]
* **Question.** Do portfolios that scale exposure by the inverse of previous-month realised variance earn alpha?
* **Markets/period.** Market, value, momentum, profitability, ROE, investment and betting-against-beta factors, and currency carry; market sample monthly 1926 to 2015.
* **Effect.** For the market portfolio an alpha of 4.9% a year, appraisal ratio 0.33 and a 25% rise in the buy-and-hold Sharpe ratio; the authors claim results hold under realistic costs and leverage limits.
* **Contrast.** L36 finds real-time implementations do not systematically beat unmanaged portfolios; spanning-regression alphas (L41) and direct out-of-sample comparisons (L36) test different things [I]. Unresolved; R41 remains CONTESTED.
* **Limits.** Abstract and introduction read; the cost and out-of-sample sections were found by keyword only.
"""
rep("\n\n## 4. Conflicting evidence and what I think explains it", entries + "\n\n## 4. Conflicting evidence and what I think explains it")
rep("| L39 | FCA rules on retail crypto exchange-traded notes and crypto derivatives (official statements, retrieved 2026-12-06) | Regulation | V (official) |",
    "| L39 | FCA rules on retail crypto exchange-traded notes and crypto derivatives (official statements, retrieved 2026-12-06) | Regulation | V (official) |\n| L40 | Intraday time-series momentum: global evidence and links to market characteristics (Li, Sakkas, Urquhart) | Microstructure | FT-a |\n| L41 | Volatility-managed portfolios (Moreira, Muir, *Journal of Finance* 2017) | Volatility / allocation (pro side) | FT-a |")
rep("| Volatility-managed portfolios | Moreira–Muir (spanning-regression alphas; [S], not read) |", "| Volatility-managed portfolios | L41 Moreira–Muir (spanning-regression alphas; FT-a) |")
rep("| Moreira, Muir (volatility-managed portfolios) [S] | Not retrieved | Do their spanning-regression results survive the real-time critique of L36? | R41 |",
    "| Moreira, Muir (volatility-managed portfolios) | Retrieved 2026-12-06 as L41 (abstract and introduction read) | Do their spanning-regression results survive the real-time critique of L36? Cost and out-of-sample sections not read in full | R41 |")
t = t.rstrip("\n") + "\n\n## 9. Revision note (2026-12-06)\nAdded L40 and L41; corrected L23 (net-of-cost result found; persistence note) and L39 (the 'ETN only' implication was wrong: direct spot access also exists, tracked as R53). Not retrieved: the HLWZ follow-up on intraday momentum and Limkriangkrai et al. (publisher pages blocked); the Asia-Pacific 2023 intraday paper is abstract-level only.\n"
LIB.write_text(t)
print("rows", len(rows), "log", len(log))
