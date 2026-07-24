from __future__ import annotations

import pandas as pd

from src.research.analysis.refinement_expansion_frontier import (
    RefinementExpansionFrontier,
)


def test_build_expansion_frontier() -> None:
    registry = pd.DataFrame(
        {
            "property": [
                "parkinson_volatility_regime",
                "pdl_distance_bucket",
            ],
            "property_value": [
                "high",
                "above",
            ],
            "property_rank": [
                1,
                2,
            ],
        }
    )

    dominance = pd.DataFrame(
        {
            "property_a": [
                "parkinson_volatility_regime",
            ],
            "property_value_a": [
                "high",
            ],
            "property_b": [
                "pdl_distance_bucket",
            ],
            "property_value_b": [
                "above",
            ],
            "classification": [
                "dominates",
            ],
        }
    )

    result = RefinementExpansionFrontier().build(
        registry=registry,
        dominance=dominance,
    )

    row = result.iloc[0]

    assert row["root_property"] == (
        "parkinson_volatility_regime"
    )
    assert row["child_property"] == (
        "pdl_distance_bucket"
    )
    assert row["relationship"] == (
        "validated_refinement"
    )
