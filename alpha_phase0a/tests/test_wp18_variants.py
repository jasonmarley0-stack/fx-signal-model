import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
import wp18_indicator_attribution as w18
import frozen_phase3 as FZ
from strategies.composite import technical_score


def _synthetic_h4(n=600, seed=3):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-03-04 02:00", periods=n, freq="4h", tz="UTC")
    close = 1.1 + np.cumsum(rng.normal(0, 0.002, n))
    high = close + rng.uniform(0, 0.002, n)
    low = close - rng.uniform(0, 0.002, n)
    return pd.DataFrame({"open": np.r_[close[0], close[:-1]], "high": high, "low": low, "close": close, "volume": 1}, index=idx)


def test_full_canonical_variant_equals_the_canonical_technical_score():
    scored = technical_score(_synthetic_h4())
    mine = w18.variant_score(scored, FZ.WP18_VARIANTS["full_canonical"])
    assert np.allclose(mine.to_numpy(), scored["tech_score"].to_numpy(), equal_nan=True)


def test_dampening_is_applied_only_when_both_orb_and_trend_weights_are_nonzero():
    frame = pd.DataFrame({"orb": [1.0], "trend": [-1.0], "pattern": [0.0]})
    assert w18.variant_score(frame, {"orb": 0.5, "trend": 0.3, "pattern": 0.2}).iloc[0] == (0.5 - 0.3) * 0.5
    assert w18.variant_score(frame, {"orb": 0.0, "trend": 1.0, "pattern": 0.0}).iloc[0] == -1.0


def test_direction_rule_matches_combine_signal_threshold():
    assert w18.direction_from_score(0.34) == "no_trade"
    assert w18.direction_from_score(0.35) == "long" and w18.direction_from_score(-0.35) == "short"


def test_every_frozen_renormalised_variant_sums_to_one():
    for name, w in FZ.WP18_VARIANTS.items():
        if name.startswith("loo_renorm"):
            assert abs(sum(w.values()) - 1.0) < 1e-12
