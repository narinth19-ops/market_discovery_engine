from __future__ import annotations

import pandas as pd

from src.research.candidate.refinement_frontier_filter import (
    RefinementFrontierFilter,
)


def test_filter_keeps_only_frontier_expansions() -> None:
    expansions = pd.DataFrame(
        {
            "candidate": [
                "parkinson_volatility_regime=high__breakout_strength_bucket=Q3",
                "parkinson_volatility_regime=low__breakout_strength_bucket=Q3",
            ],
            "base_candidate": [
                "parkinson_volatility_regime=high",
                "parkinson_volatility_regime=low",
            ],
            "added_dimension": [
                "breakout_strength_bucket",
                "breakout_strength_bucket",
            ],
            "added_value": [
                "Q3",
                "Q3",
            ],
        }
    )

    frontier = pd.DataFrame(
        {
            "root_property": [
                "parkinson_volatility_regime",
            ],
            "root_value": [
                "high",
            ],
            "child_property": [
                "breakout_strength_bucket",
            ],
            "child_value": [
                "Q3",
            ],
        }
    )

    result = RefinementFrontierFilter().apply(
        expansions=expansions,
        frontier=frontier,
    )

    assert len(result) == 1
    assert (
        result.iloc[0]["candidate"]
        ==
        "parkinson_volatility_regime=high__breakout_strength_bucket=Q3"
    )


def test_filter_handles_canonical_base_candidate_order() -> None:
    expansions = pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__parkinson_volatility_regime=high"
                    "__breakout_strength_bucket=Q3"
                ),
            ],
            "base_candidate": [
                (
                    "atr_regime=high"
                    "__parkinson_volatility_regime=high"
                ),
            ],
            "added_dimension": [
                "breakout_strength_bucket",
            ],
            "added_value": [
                "Q3",
            ],
        }
    )

    frontier = pd.DataFrame(
        {
            "root_property": [
                "parkinson_volatility_regime",
            ],
            "root_value": [
                "high",
            ],
            "child_property": [
                "breakout_strength_bucket",
            ],
            "child_value": [
                "Q3",
            ],
        }
    )

    result = RefinementFrontierFilter().apply(
        expansions=expansions,
        frontier=frontier,
    )

    assert len(result) == 1
