"""Writes SIGNAL_IQ_COMMERCIAL_OPPORTUNITY_REGISTER.csv and ALPHA_CAPITAL_AND_IMPLEMENTATION_FEASIBILITY_MATRIX.csv. Desk research only. Run from the repo root:
    .venv/bin/python alpha_phase0a/lab/tools/wp34_commercial_capital.py
No product is authorised, no customer is to be solicited, no account is opened, and nothing here is legal, tax or investment advice. 'LEGAL-REVIEW' cells list questions for a
specialist, not conclusions. Tax figures marked V were read on official gov.uk pages on 2026-12-06; everything marked UNVERIFIED must be checked before use."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# ---------------------------------------------------------------------------------------------------------------- commercial register
CCOLS = ["id", "pathway", "product_or_service", "customer_groups", "revenue_model", "differentiation_claimed", "depends_on_alpha_outputs", "demand_evidence", "regulatory_questions_for_specialist_legal_review",
         "ip_data_licence_dependencies", "key_unknowns", "status", "next_step_if_authorised", "launch_or_solicitation_authorised"]
NO = "NO"
C = [
 ("C01", "B", "Evidence library and grading service: graded, pre-registered, version-controlled research notes on published strategies, including well-researched negative findings", "Self-directed retail investors; small independent advisers; student and academic users",
  "Subscription; per-report sale", "Honest evidence grading (positive, negative, uncertain and implementation feasibility kept apart); preserves rejected ideas", "Library and register (exist); R02 outcome strengthens credibility", "None gathered [A: unknown]",
  "Whether general research publication differs from regulated advice or a financial promotion depending on how it is worded and to whom it is directed; disclaimers and 'personal recommendation' boundary", "Source papers' copyright (summaries only); free-data terms (see data-readiness report)", "Willingness to pay; competitor landscape not researched", "IDEA", "Market desk research (competitors, price points)", NO),
 ("C02", "B", "Backtest and research audit: independent review of a third party's strategy research against a pre-registration and multiple-testing standard", "Small funds, trading-education firms, prop-trading teams, individual traders",
  "Fixed-fee audits; retainer", "Reusable governance, trial ledger, access-guard and statistics from Project Alpha", "Existing governance and `portfolio_lab`/`lab` code", "None gathered [A]",
  "Whether an audit of another party's strategy could be treated as investment advice; liability, professional indemnity, confidentiality of client strategies", "Client data licences", "Demand; liability exposure", "IDEA", "Scope a sample audit template using our own Stage 1 as the specimen", NO),
 ("C03", "B", "Research-governance toolkit (software): pre-registered spec hashing, segment access guard, evidence manifests, licence ledger", "Quant researchers, student teams, small asset managers",
  "Open-core software; paid support; or licence", "Enforces held-out access and price-vs-total-return discipline in code", "`portfolio_lab`, `spec_registry`, `evidence` modules (partly built)", "None gathered [A]",
  "Software licensing; open-source licence choice; export of research tooling is unregulated as software [to confirm]", "Dependencies' licences (numpy, pandas, pyarrow); any customer data", "Market size; maintenance burden", "IDEA", "Packaging review only", NO),
 ("C04", "B", "Data provenance and licence-compliance tooling for research datasets", "Research teams using free or purchased datasets",
  "SaaS or software licence", "Licence ledger tied to every series; blocks use of series without a recorded licence entry", "`series.py` licence ledger; findings that several free sources state no licence", "Observed: several free sources carry no stated licence (data-readiness report)",
  "Whether the tool could be read as legal advice on licence compliance", "Third-party terms", "Whether customers value this", "IDEA", "None until R02 data work shows the real pain points", NO),
 ("C05", "B", "Retail execution-cost benchmarking: measured spreads, slippage and financing for UK retail CFD and spread-bet platforms", "Retail traders; comparison sites; educators",
  "Subscription data; reports; API", "Measured rather than advertised costs; Observer-type evidence", "Observer V3 evidence requirements; requires prospective data collection", "None gathered [A]",
  "Publication of comparative claims about named firms; financial promotion and defamation exposure; whether recording platform quotes breaches platform terms", "Broker API/terms of service (not reviewed)", "Access to quote data under broker terms is unverified", "IDEA", "Define measurement protocol in the Observer requirements; no collection", NO),
 ("C06", "B", "Education: courses and workshops on evidence-based investing and detecting data-snooping", "Retail investors, students, early-career analysts",
  "Course fees; membership", "Worked examples from real pre-registered studies including failures", "Library; R02 outcome", "None gathered [A]",
  "Whether educational content crosses into regulated advice or promotion; any claims of expected returns", "Reuse of source material", "Competition from free content", "IDEA", "None", NO),
 ("C07", "B", "Published model portfolio or signal (e.g. a trend-filtered passive core)", "Retail investors; IFAs",
  "Subscription", "Pre-registered, honest drawdown-versus-return disclosure", "R02 would need to reach Stage 7 and prospective evidence (Stage 8) first", "None gathered [A]",
  "Highest regulatory sensitivity: whether publishing a model portfolio or signals is a regulated activity (advising, arranging, managing, financial promotion); authorisation, appropriateness, Consumer Duty", "Index and data licences for redistributing derived series", "Whether any overlay passes the gate at all", "BLOCKED-PENDING-EVIDENCE", "None; depends on R02 and later stages", NO),
 ("C08", "A", "Own-capital systematic allocation (pathway A reference, for comparison)", "Owner-controlled capital only",
  "Net risk-adjusted return after costs and tax", "n/a", "R02 and any later survivor", "n/a", "None if solely own capital, subject to specialist confirmation of any wrapper or company structure", "Broker terms", "Capital amount undecided (D5)", "NOT-STARTED", "See capital feasibility matrix", NO),
 ("C09", "B", "White-label research for platforms or advisers", "Platforms, IFAs, robo-advisers",
  "B2B licence", "Documented methodology and evidence", "Library, register", "None gathered [A]",
  "Firm-level obligations of the recipient; whether supplying research to authorised firms is itself regulated", "Source copyrights", "Sales cycle", "IDEA", "None", NO),
 ("C10", "B", "Commentary newsletter on research findings", "Retail investors",
  "Subscription; sponsorship", "Transparent grades and corrections", "Library", "None gathered [A]",
  "Financial promotion rules; conflicts of interest if affiliate or sponsor revenue", "Source copyrights", "Audience building cost", "IDEA", "None", NO),
 ("C11", "B", "Portfolio drawdown and cost analytics dashboard", "Retail investors, small advisers",
  "SaaS", "Metrics defined and tested (drawdown, time under water, attribution) in `portfolio_lab`", "`portfolio_lab.metrics`, `attribution`", "None gathered [A]",
  "Whether analytics on a user's holdings approach regulated advice; data protection and storage of customer portfolios", "Price-data licences for display and redistribution", "Data licence cost versus subscription price", "IDEA", "None", NO),
 ("C12", "B", "Consulting on research governance for small asset managers", "Emerging managers, family offices",
  "Day rate; retainer", "Applied Project Alpha integrity framework", "Existing governance material", "None gathered [A]",
  "Professional indemnity; whether the consultant could be treated as providing investment advice", "Client confidentiality", "Own capacity", "IDEA", "None", NO),
 ("C13", "B", "Broker and platform comparison tool (cost-based)", "Retail investors",
  "Affiliate fees; subscription", "Costs measured, not advertised", "C05", "None gathered [A]",
  "Affiliate and conflict-of-interest rules; financial promotion approval regime; accuracy and defamation", "Broker terms", "Whether brokers allow data capture", "IDEA", "None", NO),
 ("C14", "B", "Licensing of derived research datasets (e.g. standardised monthly total-return panels with provenance)", "Researchers, students",
  "Dataset licence", "Provenance and point-in-time documentation", "R02 data work", "None gathered [A]",
  "Redistribution rights of every underlying source (several state no licence); database right and copyright questions", "Primary blocker: source licences", "Whether derived data can lawfully be sold", "BLOCKED-PENDING-LICENCE-REVIEW", "None", NO),
]

# ---------------------------------------------------------------------------------------------------------------- capital feasibility matrix
CAP_COLS = ["capital_gbp", "wrapper", "ISA_annual_allowance_gbp_V", "capital_as_pct_of_annual_ISA_allowance", "tax_facts_verified_2026_27", "tax_unknowns_to_verify", "instrument_eligibility_for_R02_ETF_route",
            "instrument_eligibility_for_futures_or_CFD_routes", "fixed_cost_scenario_200_pct_of_capital", "fixed_cost_scenario_1000_pct_of_capital", "fixed_cost_scenario_3000_pct_of_capital",
            "gain_needed_to_use_CGT_exempt_3000_pct_of_capital", "scalability_and_capacity_note", "platform_fee_status", "conclusion_status"]
CAPS = [5000, 10000, 25000, 50000, 100000, 250000, 1000000]
WR = {
 "ISA": ("Gains and income tax-free inside the wrapper (V: gov.uk ISA page lists stocks and shares ISA); subscription limit GBP 20,000 a year across all ISAs (V)", "Platform charges and whether specific UCITS ETFs are eligible; transfer-in rules",
         "UNVERIFIED-BACKGROUND: UCITS ETFs listed on a recognised exchange are commonly ISA-eligible; confirm per fund and platform", "UNVERIFIED: treat CFDs, spread bets and futures as ineligible until verified"),
 "SIPP": ("Annual allowance GBP 60,000 (V); tax relief rules not read on the page fetched; investments inside are outside personal CGT and dividend tax [B]", "Relief limits, charges, access age, platform and fund eligibility, withdrawal tax",
          "UNVERIFIED-BACKGROUND: ETFs generally eligible; confirm provider", "UNVERIFIED: most SIPPs do not allow CFDs or spread bets; futures unverified"),
 "GIA": ("Dividend allowance GBP 500; dividend tax 10.75% basic, 35.75% higher, 39.35% additional (V); CGT 18% inside basic-rate band and 24% above for gains from 6 April 2026 (V); CGT annual exempt amount GBP 3,000 (V, tax year not stated beside it on the page)", "Taxation of ETF distributions versus accumulation, reporting-fund status, tax on CFD/spread-bet profits (not verified), losses relief",
         "Eligible in principle; reporting-fund status per ETF unverified", "CFD and futures profits taxable; spread-bet treatment UNVERIFIED"),
 "Company": ("Corporation tax 19% small profits (under GBP 50,000), 25% main rate (over GBP 250,000), marginal relief between (V); extraction by dividend taxed as above (V)", "Set-up and annual accounting cost, investment-company status, director's loan rules, regulatory status of trading with company funds, whether the activity is trading or investing for tax",
             "UNVERIFIED: depends on account provider and company-account terms", "UNVERIFIED"),
}
FIX = {200: "annual fixed cost GBP 200 as % of capital (scenario)", 1000: "GBP 1,000", 3000: "GBP 3,000 (the roadmap's upper estimate of an annual paid-data cost is a scenario input, not a quote)"}
CAPROWS = []
for c in CAPS:
    for w, (tax, unk, etf, fut) in WR.items():
        scal = ("Capacity not binding for UCITS ETFs at this size [A]" if c <= 250000 else "Capacity for ETF route unlikely to bind; futures margin and position granularity matter more [A]")
        if c <= 10000:
            scal = "Granularity: micro futures contract values and ETF lot sizes are large relative to capital; fixed costs dominate [A]"
        CAPROWS.append({
            "capital_gbp": c, "wrapper": w, "ISA_annual_allowance_gbp_V": 20000, "capital_as_pct_of_annual_ISA_allowance": round(100.0 * c / 20000, 1) if w == "ISA" else "n/a",
            "tax_facts_verified_2026_27": tax, "tax_unknowns_to_verify": unk, "instrument_eligibility_for_R02_ETF_route": etf, "instrument_eligibility_for_futures_or_CFD_routes": fut,
            "fixed_cost_scenario_200_pct_of_capital": round(100.0 * 200 / c, 3), "fixed_cost_scenario_1000_pct_of_capital": round(100.0 * 1000 / c, 3), "fixed_cost_scenario_3000_pct_of_capital": round(100.0 * 3000 / c, 3),
            "gain_needed_to_use_CGT_exempt_3000_pct_of_capital": round(100.0 * 3000 / c, 1) if w == "GIA" else "n/a",
            "scalability_and_capacity_note": scal + (" ISA: capital above GBP 20,000 cannot be subscribed in one tax year (arithmetic from V allowance)." if w == "ISA" and c > 20000 else ""),
            "platform_fee_status": "UNVERIFIED: no platform or custody fee schedule was read; fixed-cost columns are scenarios",
            "conclusion_status": "NO CONCLUSION: arithmetic and verified tax facts only; eligibility and platform costs unverified; no allocation or account opening is implied"})

if __name__ == "__main__":
    with open(ROOT / "SIGNAL_IQ_COMMERCIAL_OPPORTUNITY_REGISTER.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(CCOLS)
        for r in C:
            assert len(r) == len(CCOLS), r[0]
            w.writerow(r)
    with open(ROOT / "ALPHA_CAPITAL_AND_IMPLEMENTATION_FEASIBILITY_MATRIX.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CAP_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(CAPROWS)
    print(len(C), len(CAPROWS))
