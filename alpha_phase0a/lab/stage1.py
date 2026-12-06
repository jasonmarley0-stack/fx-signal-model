"""Stage 1 screening pipeline (market-behaviour effectiveness) on a supplied MarketData. Stage 0 runs it on SYNTHETIC data only.

Per hypothesis: signals -> pair-lock -> boundary purge -> stop-free measurement -> primary benchmark -> paired differences -> null-centred
block-bootstrap test at the horizon-dependent block length (+ sensitivity) -> Holm across the family -> label.
Real-data loading is gated by boundaries.real_data_guard() (exact token and exact window); this module itself reads no files or network.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np

from . import benchmarks as bm
from . import stage1_report as rep
from . import stats
from .boundaries import SampleWindow
from .daily import TradingCalendar
from .execution_s1 import RESOLVED, UNRESOLVED
from .pit import MarketData
from .scan import HypothesisRun, run_hypothesis
from .strategies import direction_lookback_days

PRIMARY_BENCH = {"TC-1": "E_timing", "TC-2": "E_timing", "MR-1": "E_timing", "VB-1": "E_timing", "VB-2": "E_timing",
                 "RS-1": "E_cross_section", "SS-1": "E_placebo_window", "SS-2": "E_permutation"}
LABELS = ("PASS", "PASS_FRAGILE", "REJECT_NO_EFFECT", "REJECT_REVERSE_EFFECT", "REJECT_BELOW_COST", "INCONCLUSIVE_UNDERPOWERED", "INCONCLUSIVE_MISSINGNESS")
K_DRAWS = {"E_timing": bm.K_TIMING, "E_permutation": bm.K_PERM, "E_cross_section": bm.K_CROSS}


@dataclass
class Stage1Config:
    n_resamples: int = stats.PRIMARY_RESAMPLES
    seed: int = stats.PRIMARY_SEED
    n_min: int = 150
    ess_min: float = 100.0
    alpha: float = 0.05
    coverage_min: float = 0.95
    bench_coverage_min: float = 0.95
    family_size: Optional[int] = None
    spread_primary: Dict[str, float] = field(default_factory=dict)   # price units; ASSUMED primary (1x) full-spread scenario per pair (never observed evidence)
    require_complete_costs: bool = True                              # an economic label needs a complete, finite scenario input for every traded pair
    diagnostic_only: Tuple[str, ...] = ()                            # hypotheses whose raw result is recorded but may not be promoted (MR-1 if unresolved)
    cross_reading: str = "usd_relative"
    sensitivity: bool = True


@dataclass
class HypothesisResult:
    spec_id: str
    counts: Dict[str, int]
    coverage: Dict[str, float]
    stats_primary: Dict[str, float]
    stats_sensitivity: List[Dict[str, float]]
    gross_mean: float
    breakeven_cost_r: float
    delta_unpaired: float
    missing: Dict[str, float]
    mc: Dict[str, float]
    block_days: int = 0
    p_holm: float = float("nan")
    q_bh: float = float("nan")
    label: str = ""
    fragile: bool = False
    distribution: Dict[str, float] = field(default_factory=dict)
    power: Dict[str, float] = field(default_factory=dict)
    cost: Dict[str, float] = field(default_factory=dict)
    frequency: Dict[str, object] = field(default_factory=dict)
    duration: Dict[str, float] = field(default_factory=dict)
    absence: str = ""
    promotable: bool = True
    benchmark_mean: float = float("nan")
    dst_excluded_mean_delta: float = float("nan")
    rows: List[Dict[str, object]] = field(default_factory=list)


def _bench_for(spec: dict, run: HypothesisRun, md: MarketData, tcal: TradingCalendar, window: SampleWindow, holiday_slots, cfg: Stage1Config):
    resolved = [s for s in run.accepted if run.outcomes[s.signal_id].category == RESOLVED]
    out: Dict[str, bm.Bench] = {}
    spec_id = spec["id"]
    kind = PRIMARY_BENCH[spec_id]
    if kind == "E_timing":
        tabs: Dict[str, bm.CandidateTable] = {}
        for s in resolved:
            if s.pair not in tabs:
                tabs[s.pair] = bm.build_candidates(md, tcal, window, s.pair, s.horizon_trading_days, holiday_slots)
            excl = bm.exclusion_calendar_days(direction_lookback_days(spec), s.horizon_trading_days)
            out[s.signal_id] = bm.e_timing(s, tabs[s.pair], exclude_days=excl)
    elif kind == "E_cross_section":
        tabs = {p: bm.build_candidates(md, tcal, window, p, 5, holiday_slots) for p in md.pairs}
        for s in resolved:
            out[s.signal_id] = bm.e_cross_section(s, tabs, cfg.cross_reading)
    elif kind == "E_placebo_window":
        for s in resolved:
            out[s.signal_id] = bm.e_placebo_window(s, md)
    elif kind == "E_permutation":
        out = bm.e_permutation([(s, run.outcomes[s.signal_id].gross_r) for s in resolved])
    return out


def _mean_delta_excl_dst(rows) -> float:
    v = [r["d"] for r in rows if r["d"] is not None and np.isfinite(r["d"]) and not r["dst_mismatch_week"]]
    return float(np.mean(v)) if v else float("nan")


def evaluate_hypothesis(spec: dict, md: MarketData, tcal: TradingCalendar, window: SampleWindow, holiday_slots, cfg: Stage1Config) -> HypothesisResult:
    run = run_hypothesis(spec, md, tcal, window, holiday_slots)
    cats: Dict[str, int] = {}
    for s in run.accepted:
        c = run.outcomes[s.signal_id].category
        cats[c] = cats.get(c, 0) + 1
    counts = {"fired": len(run.fired), "pair_lock_blocked": len(run.blocked), "accepted": len(run.accepted), **cats}
    resolved = [s for s in run.accepted if run.outcomes[s.signal_id].category == RESOLVED]
    n_unres = sum(cats.get(c, 0) for c in UNRESOLVED)
    denom = len(resolved) + n_unres
    outcome_cov = len(resolved) / denom if denom else float("nan")
    bench = _bench_for(spec, run, md, tcal, window, holiday_slots, cfg)

    rows, d_vals, days, draw_var, r_all = [], [], [], [], []
    origin = min((s.label for s in resolved), default=None)
    for s in run.accepted:
        o = run.outcomes[s.signal_id]
        b = bench.get(s.signal_id)
        e = b.e if b else float("nan")
        d_i = (o.gross_r - e) if (o.category == RESOLVED and np.isfinite(e)) else float("nan")
        rows.append({"signal_id": s.signal_id, "strategy": s.strategy, "pair": s.pair, "direction": s.direction, "label": str(s.label),
                     "decision_utc": s.decision_utc.isoformat(), "entry_target_utc": s.entry_target_utc.isoformat(),
                     "exit_target_utc": s.exit_target_utc.isoformat(), "atr14": s.atr14, "risk_unit": s.risk_unit,
                     "dst_mismatch_week": s.dst_mismatch_week, "category": o.category, "gross_r": o.gross_r, "entry_px": o.entry_px,
                     "exit_px": o.exit_px, "exit_type": o.exit_type, "exit_delay_hours": o.exit_delay_hours, "benchmark_e": e,
                     "benchmark_status": b.status if b else "NA", "d": d_i})
        if o.category == RESOLVED:
            r_all.append(o.gross_r)
        if np.isfinite(d_i):
            d_vals.append(d_i)
            draw_var.append(b.draw_var)
            days.append((s.label - origin).days)
    bench_cov = len(d_vals) / len(resolved) if resolved else float("nan")
    horizon = spec["parameters"].get("horizon_days")
    L = stats.block_length(horizon)
    empty = {"n": 0, "status": "INSUFFICIENT_N", "p_raw": float("nan"), "mean": float("nan"), "ess": float("nan"), "bootstrap_se": float("nan")}
    prim = stats.paired_block_test(days, d_vals, L, cfg.n_resamples, cfg.seed) if d_vals else empty
    sens = stats.block_sensitivity(days, d_vals, L, cfg.n_resamples, cfg.seed) if (cfg.sensitivity and d_vals) else []
    kind = PRIMARY_BENCH[spec["id"]]
    mc = (stats.benchmark_mc_ratio(draw_var, K_DRAWS[kind], prim.get("bootstrap_se", float("nan")), len(d_vals)) if kind in K_DRAWS
          else {"benchmark_mc_se": 0.0, "mc_variance_share": 0.0, "mc_noise_material": False})
    e_vals = [r["benchmark_e"] for r in rows if np.isfinite(r["benchmark_e"])]
    e_mean = float(np.mean(e_vals)) if e_vals else float("nan")
    delta_unpaired = (float(np.mean(r_all)) - e_mean) if r_all and np.isfinite(e_mean) else float("nan")
    missing = rep.missingness(rows)
    cost: Dict[str, float] = {}
    if cfg.spread_primary or cfg.require_complete_costs:
        try:
            cost = rep.cost_scenarios(rows, cfg.spread_primary)
        except rep.MissingCostInputs:
            if cfg.require_complete_costs:
                raise
    dist = rep.return_distribution(r_all)
    se = prim.get("bootstrap_se", float("nan"))
    cost1 = cost.get("cost_R_1x", float("nan"))
    power = rep.power_block(se, cost1, family=cfg.family_size or 8, alpha=cfg.alpha)
    freq = rep.signal_frequency(rows, str(window.start.date()), str(window.end_exclusive.date())) if rows else {}
    de = prim.get("design_effect", float("nan"))
    dur = rep.qualification_duration(freq.get("resolved_per_year", float("nan")), de) if freq else {}
    return HypothesisResult(spec["id"], counts, {"outcome_coverage": outcome_cov, "benchmark_coverage": bench_cov}, prim, sens,
                            float(np.mean(r_all)) if r_all else float("nan"), cost1, delta_unpaired, missing, mc, block_days=L,
                            distribution=dist, power=power, cost=cost, frequency=freq, duration=dur,
                            absence=rep.absence_evidence(prim.get("ci_low", float("nan")), prim.get("ci_high", float("nan")), cost1),
                            promotable=spec["id"] not in cfg.diagnostic_only, benchmark_mean=e_mean,
                            dst_excluded_mean_delta=_mean_delta_excl_dst(rows), rows=rows)


def label_hypothesis(res: HypothesisResult, cfg: Stage1Config) -> str:
    c, st = res.coverage, res.stats_primary
    if not (c["outcome_coverage"] >= cfg.coverage_min and c["benchmark_coverage"] >= cfg.bench_coverage_min):
        return "INCONCLUSIVE_MISSINGNESS"
    n, ess = st.get("n", 0), st.get("ess", float("nan"))
    if n < cfg.n_min or not (np.isfinite(ess) and ess >= cfg.ess_min) or st.get("status") not in ("OK", "SPAN_SHORT_FOR_BLOCK"):
        return "INCONCLUSIVE_UNDERPOWERED"
    if cfg.require_complete_costs and not np.isfinite(res.breakeven_cost_r):
        raise rep.MissingCostInputs(f"{res.spec_id}: no finite preliminary cost for the economic screen; refusing to label")
    sig = res.p_holm < cfg.alpha
    delta = st["mean"]
    if sig and delta < 0:
        return "REJECT_REVERSE_EFFECT"
    if not (sig and delta > 0):
        return "REJECT_NO_EFFECT"
    if np.isfinite(res.breakeven_cost_r) and res.gross_mean < res.breakeven_cost_r:
        return "REJECT_BELOW_COST"
    return "PASS_FRAGILE" if res.fragile else "PASS"


def run_stage1(specs: List[dict], md: MarketData, tcal: TradingCalendar, window: SampleWindow, holiday_slots,
               cfg: Optional[Stage1Config] = None) -> List[HypothesisResult]:
    cfg = cfg or Stage1Config()
    results = [evaluate_hypothesis(s, md, tcal, window, holiday_slots, cfg) for s in specs]
    m = cfg.family_size or len(specs)
    ps = [r.stats_primary.get("p_raw", float("nan")) for r in results]
    ps_padded = ps + [1.0] * max(0, m - len(ps))                # un-run members of the registered family count as p = 1
    holm, bh = stats.holm_adjust(ps_padded), stats.bh_adjust(ps_padded)
    for r, h, q, spec in zip(results, holm, bh, specs):
        r.p_holm, r.q_bh = h, q
        r.fragile = stats.is_fragile(r.stats_sensitivity, r.block_days) if r.stats_sensitivity else False
        r.label = label_hypothesis(r, cfg)
    return results


def load_real_market(authorisation: str, window: SampleWindow):
    """Load stored H1 for the single authorised Stage 1 screen (see real_data.py). Refused for any other authorisation or window."""
    from .real_data import load_stage1_market
    return load_stage1_market(authorisation, window)
