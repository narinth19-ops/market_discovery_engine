from __future__ import annotations

import pandas as pd

from src.research.reporting.refinement_family_ranking import (
    RefinementFamilyRankingBuilder,
)


def test_build_ranks_refinement_families() -> None:
    source = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "added_dimension": [
                "breakout_strength_bucket",
                "parkinson_volatility_regime",
            ],
            "added_value": [
                "Q3",
                "high",
            ],
            "return_gain": [
                0.01,
                0.02,
            ],
            "incremental_edge_score": [
                0.03,
                0.02,
            ],
            "expansion_stability_score": [
                0.9,
                0.8,
            ],
            "hierarchy_depth": [
                1,
                1,
            ],
        }
    )

    result = RefinementFamilyRankingBuilder().build(
        source
    )

    assert len(result) == 2

    assert result.iloc[0]["added_dimension"] == (
        "breakout_strength_bucket"
    )

    assert "family_rank" in result.columns
    assert "family_score" in result.columns
