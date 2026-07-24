from __future__ import annotations

import pandas as pd

from src.research.analysis.refinement_family_robustness_ranker import (
    RefinementFamilyRobustnessRanker,
)


def test_ranker_orders_by_family_score() -> None:
    source = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "added_dimension": [
                "x",
                "y",
            ],
            "added_value": [
                "1",
                "2",
            ],
            "mean_yearly_r": [
                0.05,
                0.03,
            ],
            "positive_year_ratio": [
                1.0,
                0.8,
            ],
            "worst_year_r": [
                -0.01,
                -0.05,
            ],
            "mean_profit_factor": [
                1.15,
                1.05,
            ],
            "mean_trades_per_year": [
                1000,
                1000,
            ],
        }
    )

    result = RefinementFamilyRobustnessRanker().rank(
        source
    )

    assert result.iloc[0]["family_id"] == "FAMILY_0001"
    assert result.iloc[0]["family_rank"] == 1
    assert "family_score" in result.columns
