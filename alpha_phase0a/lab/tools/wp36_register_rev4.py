"""WP36: register revision 4 and library note (directive D6, 2026-12-06). Desk research only. Idempotent: refuses to run twice (R56 present)."""
import csv, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
TODAY = "2026-12-06"
REG = ROOT / "ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv"
LOG = ROOT / "ALPHA_REGISTER_CHANGE_LOG.csv"
LIB = ROOT / "ALPHA_EMPIRICAL_RESEARCH_LIBRARY.md"
rows = list(csv.DictReader(open(REG, newline="")))
cols = list(rows[0].keys())
if any(r["id"] == "R56" for r in rows):
    sys.exit("already applied")
log = list(csv.DictReader(open(LOG, newline="")))
logcols = list(log[0].keys())
by = {r["id"]: r for r in rows}

def change(rid, field, new, reason, source):
    old = by[rid][field]
    by[rid][field] = new
    by[rid]["last_reviewed"] = TODAY
    log.append({"date": TODAY, "id": rid, "field": field, "old": old, "new": new, "reason": reason, "source": source})

change("R20", "next_step", "Stage 0 protocol final draft and Stage 1 purchase-ready business case delivered; stopped at the purchase approval gate", "directive D4/D5 (2026-12-06 second review)", "ALPHA_R20_STAGE0_PROTOCOL.md; ALPHA_R20_STAGE1_PROCUREMENT_BUSINESS_CASE.md")
change("R20", "statistical_feasibility", by["R20"]["statistical_feasibility"] + " | Stage 0 power for the actual primary window (2018-2022, about 1,257 days): expected HAC t 1.99 at the published effect; P(PERSISTS) 0.64 at full effect, P(DEMONSTRATED_DECAY) 0.26 at zero effect; IMPRECISE is the modal outcome", "power recalculated for the actual primary period", "ALPHA_R20_STAGE0_POWER.csv")
change("R02", "next_step", "V3 specification reconciled; stopped before acquisition until engineering controls are accepted (Codex); purchase approvals for SPY and IEF at the gate", "directive D1-D3 (2026-12-06 second review)", "ALPHA_R02_PREREGISTERED_SPECIFICATION_V3.md")
change("R52", "next_research_action", "Stream F: ETN fee table recorded (0.05% to 2.00%); verify on issuer pages; ISA position after 6 April 2026 unresolved", "D6", "ALPHA_PARALLEL_STREAM_FINDINGS.md")
change("R53", "transaction_costs", "Kraken pro maker 0-0.26% and taker 0.08-0.40% depending on source; instant buy 1%; Coinbase advanced maker 0.25-0.40% and taker 0.50-0.60%, simple-buy spread up to 3.99% [S, affiliate pages]", "D6", "ALPHA_PARALLEL_STREAM_FINDINGS.md")

def new(rid, **d):
    r = {c: "" for c in cols}
    r.update(d)
    r["id"] = rid
    r["first_registered"] = TODAY + " (this commit)"
    r["last_reviewed"] = TODAY
    rows.append(r)
    log.append({"date": TODAY, "id": rid, "field": "NEW ROW", "old": "", "new": d["opportunity"], "reason": "directive D6: new research question from the desk streams", "source": d.get("library_refs", "")})

common = dict(roadmap_stage_reached="1", positive_evidence_strength="Weak", negative_evidence_strength="", uncertainty_class="UNINVESTIGATED", verification_status="ABSTRACT-ONLY", first_registered=TODAY)
new("R56", area="Volatility", opportunity="Downside-volatility-scaled managed portfolios (scale exposure by downside rather than total volatility)", markets_instruments="Equity and factor portfolios; ETFs",
    mechanism="Downside risk is priced differently from total risk; scaling by downside risk may avoid the instability found for total-volatility scaling", evidence_grade="E1", evidence_basis="AB: Wang and Yan (2021), search summary only; contrast L36",
    status="UNVERIFIED-BACKGROUND", next_step="Retrieve and read Wang and Yan (2021); compare with L36 and L41", library_refs="L36 L41", commercial_implementation_feasibility="Uncertain",
    implementer_class_of_evidence="Academic factor portfolios", source_provenance="search result 2026-12-06", grade_history="2026-12-06 v4 initial E1",
    precise_empirical_question="Does downside-volatility scaling beat unmanaged portfolios out of sample and after costs in an ETF implementation, and does it avoid the structural instability reported in L36?",
    next_research_action="Stream G: literature retrieval", persistence="Unknown", transaction_costs="Not assessed", uk_retail_route="ETFs", scalability="High", research_complexity="Low", commercial_value="Unknown", data_availability="Free index data",
    **{k: v for k, v in common.items() if k not in ("first_registered",)})
new("R57", area="Allocation", opportunity="Conditional multifactor portfolios that time factor exposures out of sample, net of costs", markets_instruments="Equity factor portfolios",
    mechanism="Conditioning information improves factor allocation", evidence_grade="E1", evidence_basis="AB: DeMiguel, Martin-Utrera, Uppal (Journal of Finance 2024), search summary only",
    status="UNVERIFIED-BACKGROUND", next_step="Retrieve and read; check implementability for retail ETF factor products", library_refs="L36 L41", commercial_implementation_feasibility="Uncertain",
    implementer_class_of_evidence="Academic factor portfolios", source_provenance="search result 2026-12-06", grade_history="2026-12-06 v4 initial E1",
    precise_empirical_question="Do the conditional multifactor gains survive realistic retail factor-ETF availability, costs and the real-time critiques in L36?", next_research_action="Stream G: literature retrieval",
    persistence="Unknown", transaction_costs="Authors claim net of costs; not verified", uk_retail_route="Factor ETFs (availability unverified)", scalability="Medium", research_complexity="Medium", commercial_value="Unknown",
    data_availability="Index and factor data (licences vary)", **{k: v for k, v in common.items() if k not in ("first_registered",)})
new("R58", area="Crypto", opportunity="Retail execution cost and depth for a long/flat Bitcoin trend rule across spot venues and ETNs", markets_instruments="BTC spot at FCA-registered venues; UK-listed BTC ETNs",
    mechanism="Net outcome depends on fees, spreads, depth and tax rather than on signal quality alone", evidence_grade="E1", evidence_basis="S: fee and depth figures from comparison pages (affiliate-funded), ETN charges from issuer announcements via search",
    status="WATCH", next_step="Collect fee schedules and a depth sample from the venues' own pages; compute annual cost for assumed trade counts", library_refs="L37 L39", commercial_implementation_feasibility="Plausible",
    implementer_class_of_evidence="Retail venue data", source_provenance="search results 2026-12-06", grade_history="2026-12-06 v4 initial E1",
    precise_empirical_question="For a UK retail account, what is the annual execution and holding cost of a long/flat BTC rule at plausible turnover through spot versus ETN, and how does it compare with published trend premia?",
    next_research_action="Stream F: primary-source fee schedules", persistence="Fee schedules change frequently", transaction_costs="See evidence basis", uk_retail_route="Spot venues and LSE ETNs", scalability="Moderate", research_complexity="Low", commercial_value="Enabler",
    data_availability="Public pages", **{k: v for k, v in common.items() if k not in ("first_registered",)})
new("R59", area="Crypto", opportunity="Cross-market relationships of Bitcoin with equities and gold as a conditioning or risk-management signal", markets_instruments="BTC, equity indices, gold",
    mechanism="Cross-asset spillovers and regime dependence", evidence_grade="E0", evidence_basis="none retrieved: the 2026-12-06 search did not return spillover evidence", status="BACKLOG-LITERATURE",
    next_step="Literature search on spillover and regime dependence", library_refs="", commercial_implementation_feasibility="Unknown", implementer_class_of_evidence="n/a", source_provenance="gap identified 2026-12-06",
    grade_history="2026-12-06 v4 initial E0", precise_empirical_question="Is there stable conditioning information in equity or gold returns for Bitcoin trend strategies after 2018?", next_research_action="Stream F literature step",
    persistence="Unknown", transaction_costs="n/a", uk_retail_route="n/a", scalability="n/a", research_complexity="Medium", commercial_value="Unknown", data_availability="Free public price series (licences vary)",
    **{k: v for k, v in common.items() if k not in ("first_registered",)})
new("R60", area="FX", opportunity="Executable financing audit for FX carry: measure the platform's tom-next, admin fee and weekend accrual against policy-rate proxies", markets_instruments="G10 FX CFDs and spread bets",
    mechanism="Net carry equals the platform's tom-next differential less the admin fee, which can differ materially from the policy-rate differential", evidence_grade="E2",
    evidence_basis="S: IG pages (22:00 London charge, 1% or 1.5% admin fee, 360 divisor, Wednesday multiplier; conflicts recorded); V: official policy rates", status="FEASIBILITY",
    next_step="Record the platform's published swap table for several pairs on several dates (needs an account or a platform screenshot; no account is authorised)", library_refs="L18 L19 L20", commercial_implementation_feasibility="Plausible",
    implementer_class_of_evidence="Provider schedules", source_provenance="library; ALPHA_PARALLEL_STREAM_FINDINGS.md", grade_history="2026-12-06 v4 initial E2",
    precise_empirical_question="Does the platform's executable carry for the widest-differential pair-directions exceed the proxy-based ceiling less costs, and is it stable across rate regimes?",
    next_research_action="Stream D: obtain a dated public swap table or screenshot; no account", persistence="Rates change at each central-bank meeting", transaction_costs="spread 1.3 to 3.9 pips on pairs checked [S, undated]; admin fee 1% to 1.5%",
    uk_retail_route="FX CFD or spread bet", scalability="Medium", research_complexity="Low", commercial_value="Medium", data_availability="Public pages; platform swap tables need an account",
    **{k: v for k, v in common.items() if k not in ("first_registered",)})
with open(REG, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(LOG, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=logcols); w.writeheader(); w.writerows(log)
t = LIB.read_text().rstrip("\n")
t += "\n\n## 10. Revision note (2026-12-06, second review)\nNo new full-entry sources were read this round. Leads added to the register at abstract/search level: Wang and Yan (2021) and DeMiguel, Martin-Utrera and Uppal (2024) (R56, R57); crypto trend and venue-cost sources (R58, R59); IG funding conventions (R60). Publication dates recorded for R20: Gao et al. first draft March 2014, Dec 2015 version, JFE 129(2) August 2018 (DOI 10.1016/j.jfineco.2018.05.009); Li, Sakkas and Urquhart online 21 Jan 2021 (Journal of Financial Markets 57, 100619, 2022); Baltussen et al. online 4 May 2021 (JFE 142(1), 377-403); Zarattini, Aziz and Barbon first version 10 May 2024, version of 3 Feb 2025. Gao Table 1 and Table 4 statistics used in the R20 Stage 0 protocol: whole-sample R-squared 1.6% (crisis 4.1%, excluding crisis 0.8%); timing return 6.67% with Newey-West t 4.36; always-long last half-hour -1.11%.\n"
LIB.write_text(t)
print(len(rows))
