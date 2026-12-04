# Project Alpha — Phase 2, WP13: Benchmark Results

**Descriptive comparison only — no strategy selection, no optimisation.** Evaluated on the authorised
development+validation evidence (1,681–1,684 scored instances per horizon), never the reserved
untouched period.

## Method

- **Benchmark E (direction-matched random entry)**: for each real canonical signal, a seeded (seed
  `20261204`, reproducible), randomly chosen H4 bar-close on the *same pair* with the *same direction* —
  isolates whether the real signals' specific timing carries information beyond "this pair tended to
  move this way during the window."
- **Benchmark D (simple trend-following)**: a naive 20/50 H1 moving-average crossover, evaluated at the
  *exact same* bar-close instants as the real canonical signals (not a separate sample) — tests whether
  the canonical strategy's ORB/trend/pattern composite earns its complexity over the simplest reasonable
  directional rule.
- Both measured with the identical fixed-horizon method as Control C (`measurement.fixed_horizon_price`,
  backward-only, no future information), at 4/8/12/24/30h.

## Results

| Horizon | Control C (canonical) | Benchmark E (random) | Benchmark D (trend) |
|---|---|---|---|
| 4h | 49.7% | 50.5% | 50.7% |
| 8h | 51.2% | 50.9% | 51.3% |
| 12h | 51.0% | 51.1% | 52.2% |
| 24h | 50.7% | 49.5% | 50.1% |
| 30h | 49.6% | 49.5% | 49.1% |

## Finding

**All three — the canonical strategy, a direction-matched random benchmark, and a simple trend-following
benchmark — are statistically indistinguishable, clustering tightly around 50% at every horizon tested.**
No horizon shows the canonical strategy meaningfully outperforming either benchmark. Combined with
Control B's near-exactly-50% win rate at a symmetric 1:1 R:R (`ALPHA_HISTORICAL_PERFORMANCE_REPORT.md`),
this is a consistent picture across two independent measurement approaches (barrier-based and
fixed-horizon): **no measurable directional edge is found for the canonical strategy over this
historical development+validation window.**

This does not establish that the strategy has *no* edge under any configuration — only the specific
canonical configuration (A3, tech-only, as actually deployed) was tested, and only against this
historical period under the measurement conventions documented throughout this phase (mid-price
mechanics, no historical bid/ask at this scale). Per the explicit instruction, no alternative
configuration was run, and no conclusion is drawn about the untouched prospective period, which remains
unexamined.