"""Writes the live ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv (schema v2) and ALPHA_REGISTER_CHANGE_LOG.csv. Desk research only.  Run from the repo root:
    .venv/bin/python alpha_phase0a/lab/tools/wp34_register_v2.py

Management decision D1 (2026-12-06): the register is a permanent, version-controlled artefact. IDs are stable and never reused or deleted. Four things are kept apart:
  positive_evidence_strength | negative_evidence_strength | uncertainty_class | commercial_implementation_feasibility
so that a well-investigated negative finding is not recorded the same way as an uninvestigated hypothesis. Provenance, verification status, review dates, grade history
and the next research action are recorded per row. R01-R46 content comes unchanged from wp31_register.py (v1, commit 420f27b) except where the change log says otherwise.
All ratings below are my judgement [I] on the evidence in the library, not published statistics.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wp31_register as v1  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
TODAY = "2026-12-06"
NEW_COLS = ["positive_evidence_strength", "negative_evidence_strength", "uncertainty_class", "commercial_implementation_feasibility", "implementer_class_of_evidence",
            "source_provenance", "verification_status", "first_registered", "last_reviewed", "grade_history", "precise_empirical_question", "next_research_action"]
COLS = v1.COLS + NEW_COLS

# id: (positive, negative, uncertainty, implementation feasibility, implementer class of the evidence, precise empirical question, next research action)
S, M, W, N = "Strong", "Moderate", "Weak", "None"
INV, INS, CON, WELL = "UNINVESTIGATED", "INSUFFICIENT-EVIDENCE", "CONTESTED", "WELL-INVESTIGATED"
OV = {
 "R01": (S, M, CON, "Uncertain", "Institutional leveraged futures (CTA-type); not retail", "After costs and for instruments a UK retail account can hold, does diversified multi-asset trend retain a positive risk-adjusted return since 2009, and does the L04 critique (pooled t-statistic below bootstrap critical values) survive full-text reading?", "Obtain full text of L04 (author version); document retail route; paid data only through a D6 business case after R02 reports"),
 "R02": (M, W, INS, "Plausible", "Portfolio-level ETF-type allocation (Faber is single-author, backtest)", "Does a 10-month MA or 12-month sign filter on a matched passive multi-asset core reduce maximum drawdown by 25% or more without an annualised net shortfall above 1pp, in post-publication data, in a way not driven by one episode?", "Frozen specification and data-readiness report delivered (this commit); stop at management review gate"),
 "R03": (S, M, CON, "Uncertain", "As R01", "As R01 (equity-index component)", "None separate; merged into R01"),
 "R04": (M, W, INS, "Uncertain", "Institutional futures; academic long-only/long-short", "Does trend in commodities and equities (1969-2015, L35) persist after costs and the 2010s, and does the effect depend on the currency component?", "Read L35 results tables in full; Stream C desk step"),
 "R05": (M, W, INS, "Uncertain", "Institutional futures", "Is government-bond trend/carry profitable after costs for a retail ETF or CFD implementation, given the 2022 regime?", "Stream A: full text of L08/L09; no data"),
 "R06": (W, W, CON, "Uncertain", "Academic daily rules; retail evidence absent", "Do daily technical FX rules survive realistic retail spreads outside the original samples (Hsu et al. versus Neely-Weller intraday)?", "Obtain Hsu et al. full text (not retrievable this session)"),
 "R07": (S, M, INS, "Poor", "Institutional/forward-based; retail CFD financing differs", "Does the G10 carry differential exceed retail CFD admin fees and spreads for any pair-direction, net of crash risk (L19)?", "Stream D arithmetic complete at desk level (see parallel-stream findings); needs IG fee basis confirmation"),
 "R08": (M, M, INS, "Uncertain", "Academic long-short; costs significant (L18)", "Does currency momentum survive retail transaction costs after 2008 and are returns concentrated in few episodes?", "Stream D; read L18 cost section against retail spreads"),
 "R09": (M, N, INV, "Uncertain", "Academic/institutional", "Is cross-asset carry (Koijen et al.) net-positive after costs for retail-accessible instruments?", "Obtain full text (blocked this session)"),
 "R10": (M, N, INS, "Uncertain", "Institutional futures", "Is commodity roll yield capturable after costs via ETCs or micro futures?", "Stream C desk step"),
 "R11": (M, N, INS, "Uncertain", "Institutional futures", "Is bond carry/roll-down net-positive after costs for UK retail routes?", "Stream A"),
 "R12": (M, W, CON, "Uncertain", "Academic long-short", "Do value and momentum across asset classes persist after publication and costs?", "Stream A: full text of L08"),
 "R13": (M, M, WELL, "Poor", "Academic long-short, many small caps", "n/a: investigated; retail route absent", "Preserved; revisit only if a long-only low-turnover implementation is proposed"),
 "R14": (W, W, INS, "Uncertain", "Retail ETF but little evidence", "Do UCITS factor ETFs deliver their factor premia net of fund costs?", "Stream A"),
 "R15": (W, N, INV, "Unassessed", "Unknown", "Does betting-against-beta survive costs and post-publication decay?", "Stream A"),
 "R16": (M, M, WELL, "Poor", "Liquidity providers; retail is the demander", "n/a: reward accrues to liquidity suppliers (L16)", "Preserved"),
 "R17": (W, M, WELL, "Poor", "Institutional/academic", "n/a: net returns modest after costs (L17)", "Preserved"),
 "R18": (N, M, WELL, "Poor", "Our own tests (Stage 1)", "n/a: tested; not established", "Preserved as closed"),
 "R19": (W, N, INV, "Unassessed", "Unknown", "Does long-run FX value/PPP reversion yield a net-of-financing edge at horizons a retail CFD can hold?", "Stream D literature step"),
 "R20": (S, W, INS, "Plausible", "Academic (L23/L24 gross); commercial authors for leveraged variant (L38)", "After 2013, is the first-half-hour/last-half-hour effect still present, and is its gross edge larger than retail round-trip spread and one-day financing?", "Stream E arithmetic done; persistence after 2013 needs a minute-data study (paid) -> D6 business case only if arithmetic stays favourable"),
 "R21": (S, S, WELL, "Poor", "Dealers (liquidity premium); demanders lose net", "n/a: demander net return significantly negative (L21)", "Preserved"),
 "R22": (W, N, INV, "Unassessed", "Unknown", "Does FX order flow predict returns at horizons achievable by a retail account?", "Stream A"),
 "R23": (W, M, INV, "Poor", "Latency-sensitive institutions", "n/a on retail latency", "Preserved"),
 "R24": (W, N, INV, "Unassessed", "Unknown", "Do round-number and stop-cluster effects persist after costs?", "Stream A"),
 "R25": (M, N, INS, "Plausible", "Conditioning variable, not a trade", "Which state variable (VIX, funding stress) conditions the performance of R02 variants without becoming a tuned parameter?", "Hold: only inside pre-registered robustness sets"),
 "R26": (M, M, WELL, "Poor", "Academic, decayed", "n/a: decayed after 2015 on some definitions (L26)", "Preserved"),
 "R27": (W, N, INV, "Unassessed", "Unknown", "Do macro announcement surprises create tradable retail edge after spreads widen?", "Stream A; needs point-in-time consensus data"),
 "R28": (W, N, INV, "Unassessed", "Unknown", "Does macro-regime allocation beat a passive core out of sample with point-in-time data?", "Backlog: see R50"),
 "R29": (M, W, CON, "Uncertain", "Academic long-short", "Is same-calendar-month seasonality implementable after costs in index ETFs?", "Stream A"),
 "R30": (W, M, INV, "Unassessed", "Unknown; multiple-testing risk high", "Which calendar anomalies survive correction for the number of anomalies examined?", "Stream A: data-snooping literature"),
 "R31": (M, N, INS, "Uncertain", "Academic", "Does open interest growth predict returns net of costs after 2012?", "Stream A"),
 "R32": (W, N, INV, "Unassessed", "Unknown", "Do COT extremes carry out-of-sample signal in FX and commodities?", "Stream A: COT literature"),
 "R33": (W, N, INS, "Plausible", "Conditioning variable", "Can aggregate sentiment condition risk without becoming a tuned parameter?", "Hold"),
 "R34": (W, N, INV, "Unassessed", "Unknown", "Do attention/text sentiment signals persist beyond short samples?", "Stream A and R48"),
 "R35": (M, W, INS, "Plausible", "Academic cross-section, many small coins (L31, L37)", "Does the crypto size/momentum/trend premium survive after 2022, in liquid coins and after retail ETN/exchange costs?", "Stream F: L37 added; UK access route R52"),
 "R36": (W, W, INS, "Plausible", "Academic, short sample", "Does Bitcoin time-series momentum persist in cycles after 2018?", "Stream F"),
 "R37": (W, M, INV, "Poor", "Institutional with exchange accounts", "n/a for retail transfer-and-latency constraints", "Preserved"),
 "R38": (M, W, INS, "Uncertain", "Index-level (BXM); retail options access unverified", "Can a UK retail account earn the variance risk premium after option costs without unacceptable tail risk?", "Stream G; verify retail options access and tax"),
 "R39": (N, S, WELL, "Poor", "Retail ETP holders lose", "n/a: negative economic value (L33)", "Preserved"),
 "R40": (N, W, INV, "Poor", "Unknown", "n/a: tail risk; not for retail", "Preserved"),
 "R41": (W, M, CON, "Uncertain", "Academic factor portfolios", "Do volatility-managed portfolios beat the unmanaged portfolio out of sample after costs in a UK retail ETF implementation, given L36's finding of structural instability?", "Stream G: L36 read (FT-a); read Moreira-Muir for the pro side"),
 "R42": (S, N, WELL, "Plausible", "Retail ETF (control)", "Which diversified passive reference (60/40 or 80/20) is the pre-registered yardstick?", "Freeze with R02 specification"),
 "R43": (M, W, WELL, "Plausible", "Academic", "n/a: 1/N is hard to beat (L34)", "Preserved as null"),
 "R44": (W, N, INV, "Unassessed", "Unknown", "Does risk parity beat a matched passive core after leverage costs in a retail wrapper?", "Stream A"),
 "R45": (W, N, INV, "Unassessed", "Practitioner origin", "Is dual momentum distinguishable from R02 after trial counting?", "Hold until R02 reports"),
 "R46": (N, N, INV, "Unassessed", "n/a (enabler)", "Which wrapper/instrument combination minimises tax and cost drag for the surviving strategies?", "See capital and implementation feasibility matrix"),
}
GRADE_CHANGES = {  # id: (new grade, note)
    "R41": ("E2", "E1 -> E2: L36 (Cederburg et al.) read at FT-a level supplies contrary evidence; the pro side (Moreira-Muir) still unread, so status CONTESTED"),
}
EXTRA_REFS = {"R01": "L35", "R03": "L35", "R04": "L35", "R20": "L38", "R35": "L37", "R36": "L37", "R41": "L36", "R52": "L39"}
STATUS_CHANGES = {"R41": "CONTESTED"}


def provenance(row):
    b = row["evidence_basis"]
    refs = row["library_refs"]
    return f"library: {refs or 'none'}; basis: {b}"[:300]


def verification(row):
    b = row["evidence_basis"]
    if row["id"] in ("R18", "R42", "R46"):
        return "OWN-WORK-OR-CONTROL"
    if "[B]" in b and "FT" not in b:
        return "UNVERIFIED-BACKGROUND"
    if "FT:" in b or b.startswith("FT"):
        return "FULL-TEXT-TARGETED-PASSAGES"
    if "FT-a" in b:
        return "FULL-TEXT-ABSTRACT-ONLY"
    if "AB" in b:
        return "ABSTRACT-ONLY"
    return "SECONDARY-OR-ASSUMPTION"


def finalise():
    rows = []
    log = []
    for r in v1.R:
        d = dict(r)
        rid = d["id"]
        old_grade, old_status, old_refs = d["evidence_grade"], d["status"], d["library_refs"]
        pos, neg, unc, impl, who, q, nxt = OV[rid]
        if rid in EXTRA_REFS:
            d["library_refs"] = (d["library_refs"] + " " + EXTRA_REFS[rid]).strip()
        hist = f"{TODAY} v1 {old_grade} {old_status}"
        if rid in GRADE_CHANGES:
            d["evidence_grade"], note = GRADE_CHANGES[rid]
            hist += f"; {TODAY} v2 {note}"
            log.append((TODAY, rid, "evidence_grade", old_grade, d["evidence_grade"], note, "L36"))
        if rid in STATUS_CHANGES:
            d["status"] = STATUS_CHANGES[rid]
            log.append((TODAY, rid, "status", old_status, d["status"], "contrary evidence read; effect contested", "L36"))
        if rid in EXTRA_REFS:
            log.append((TODAY, rid, "library_refs", old_refs, d["library_refs"], "new library entry added this review", EXTRA_REFS[rid]))
        d.update({"positive_evidence_strength": pos, "negative_evidence_strength": neg, "uncertainty_class": unc, "commercial_implementation_feasibility": impl,
                  "implementer_class_of_evidence": who, "source_provenance": provenance(d), "verification_status": verification(d), "first_registered": "2026-12-06 (commit 420f27b)",
                  "last_reviewed": TODAY, "grade_history": hist, "precise_empirical_question": q, "next_research_action": nxt})
        rows.append(d)
    new = [
        ("R47", "ML / return prediction", "Machine-learning aggregation of technical or fundamental signals for return prediction", "Equities, crypto, multi-asset", "Aggregating many weak signals", "E2",
         "FT-a: L37 (CTREND, crypto); [B] equity ML literature not retrieved", "Weak-Moderate", "Unknown", "Depends on feature data", "Overfitting and multiplicity risk very high; needs strict nested out-of-sample design",
         "Turnover-sensitive; authors report survival of costs in crypto (L37)", "Model retraining and a pre-registered pipeline", "Model risk", "High", "Low-moderate", "Depends on asset", "Unknown", "BACKLOG-LITERATURE", "1",
         "Literature step only; no engineering", "L37"),
        ("R48", "Alternative data", "Alternative-data signals (web, card spend, satellite, text)", "Equities, macro", "Information not yet in prices", "E1", "[B] not retrieved", "Weak", "Unknown",
         "Typically paid; licence terms restrictive", "Unknown", "Data cost likely exceeds retail scale [A]", "Vendor integration", "Data and vendor risk", "High", "Low", "Unlikely at retail scale [A]", "Unknown",
         "BACKLOG-LITERATURE", "1", "Literature step: academic evidence on retail-accessible alternative data and free sources", ""),
        ("R49", "Cross-market predictability", "Cross-market lead-lag and predictive relationships (e.g. bond-equity, commodity-currency, cross-country)", "Multi-asset", "Slow information diffusion across markets", "E1", "[B] not retrieved", "Weak-Moderate",
         "Unknown", "Free index data", "Multiple-testing risk very high", "Low if monthly", "Monthly", "Unknown", "Moderate", "High", "ETFs", "Unknown", "BACKLOG-LITERATURE", "1",
         "Literature step: replication evidence and post-publication behaviour", "L15"),
        ("R50", "Regime identification", "Market regime identification and regime-conditioned allocation", "Multi-asset", "State-dependent premia", "E1", "[B]; L36 documents structural instability of conditioning relations", "Moderate", "Unknown",
         "Free macro/market data; vintages needed", "Regime labels are noisy and estimated in-sample", "Low if monthly", "Monthly", "Model instability", "High", "High", "ETFs", "Unknown", "BACKLOG-LITERATURE", "1",
         "Literature step including contrary studies; links R28 and R41", "L36"),
        ("R51", "Multi-strategy construction", "Combining several weak edges into one portfolio", "Multi-asset", "Diversification across independent edges", "E1",
         "AB: L34 (estimation error dominates optimisation); diversification arithmetic [A]", "Moderate", "Medium if edges exist", "Depends on components", "Benefit requires component edges to be real and uncorrelated",
         "Sum of component costs", "Operational complexity grows with components", "Correlation instability", "High", "High", "ETFs/CFDs/futures", "Unknown", "BACKLOG-LITERATURE", "1",
         "Literature step; no construction until two or more components pass independent gates", "L34"),
        ("R52", "Implementation", "UK retail access to crypto exposure through FCA-permitted exchange-traded notes", "UK-listed crypto ETNs", "Access route, not an edge", "E3 (rules verified)",
         "V: FCA statements fetched 2026-12-06 (L39)", "n/a", "Enabler for R35/R36", "Public product data", "n/a", "Product fees and spreads not verified", "Appropriateness test; RMMI regime", "No FSCS cover; high volatility", "Low", "Moderate", "ETNs on UK recognised exchanges; derivatives still banned", "Rules changed 8 Oct 2025",
         "ENGINEERING-ENABLER", "2", "Verify product list, fees and tax/wrapper eligibility before any crypto study", "L39"),
    ]
    n_core = len(v1.COLS)
    qn = {
        "R47": ("Weak", N, INV, "Unassessed", "Academic/crypto cross-section", "Do ML-aggregated signals retain net-of-cost out-of-sample value after the sample used to build them?", "Stream A backlog"),
        "R48": (W, N, INV, "Poor", "Institutional", "Is there any alternative-data source free or cheap enough for retail scale with documented out-of-sample value?", "Stream A backlog"),
        "R49": (W, N, INV, "Unassessed", "Academic", "Which cross-market predictive relationships replicate out of sample once multiplicity is controlled?", "Stream A backlog"),
        "R50": (W, W, INV, "Unassessed", "Academic", "Can regimes be identified in real time with point-in-time data well enough to improve a passive core?", "Stream A backlog"),
        "R51": (W, N, INV, "Unassessed", "n/a", "Under what conditions do several weak edges combine to a net improvement after costs?", "Stream A backlog"),
        "R52": (S, N, WELL, "Plausible", "Retail ETN holders (rules)", "Which UK-listed crypto ETNs exist, at what ongoing fees and spreads, and in which wrappers are they eligible?", "Stream F desk step"),
    }
    for vals in new:
        rid = vals[0]
        base = dict(zip(v1.COLS, vals))
        pos, neg, unc, impl, who, q, nxt = qn[rid]
        base.update({"positive_evidence_strength": pos, "negative_evidence_strength": neg, "uncertainty_class": unc, "commercial_implementation_feasibility": impl, "implementer_class_of_evidence": who,
                     "source_provenance": provenance(base), "verification_status": "OFFICIAL-SOURCE-VERIFIED" if rid == "R52" else "UNVERIFIED-BACKGROUND-OR-ABSTRACT", "first_registered": TODAY + " (this commit)",
                     "last_reviewed": TODAY, "grade_history": f"{TODAY} v2 initial {base['evidence_grade']}", "precise_empirical_question": q, "next_research_action": nxt})
        rows.append(base)
        log.append((TODAY, rid, "NEW ROW", "", base["opportunity"], "meaningful new opportunity or backlog area (management D1/D2)", base["library_refs"]))
    log.insert(0, (TODAY, "R01-R46", "SCHEMA v1 -> v2", "22 columns", "34 columns", "added D1 columns: separated positive evidence, negative evidence, uncertainty class and commercial implementation feasibility; provenance; verification; review dates; grade history; precise question; next action", "management mandate D1"))
    return rows, log


if __name__ == "__main__":
    rows, log = finalise()
    assert len({r["id"] for r in rows}) == len(rows) == 52
    with open(ROOT / "ALPHA_FINANCIAL_OPPORTUNITY_REGISTER.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(ROOT / "ALPHA_REGISTER_CHANGE_LOG.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["date", "id", "field", "old", "new", "reason", "source"])
        w.writerows(log)
    from collections import Counter
    print(len(rows), "rows", dict(Counter(r["uncertainty_class"] for r in rows)))
    print(dict(Counter(r["verification_status"] for r in rows)))
