from __future__ import annotations

import pandas as pd

from src.research.analysis.refinement_property_registry import (
    RefinementPropertyRegistry,
)


def test_build_property_registry() -> None:
    source = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "added_dimension": [
                "parkinson_volatility_regime",
                "parkinson_volatility_regime",
            ],
            "added_value": [
                "high",
                "high",
            ],
            "family_score": [
                0.5,
                0.3,
            ],
            "mean_yearly_r": [
                0.05,
                0.03,
            ],
            "positive_year_ratio": [
                1.0,
                0.9,
            ],
            "mean_profit_factor": [
                1.1,
                1.05,
            ],
            "worst_year_r": [
                0.0,
                -0.02,
            ],
        }
    )

    result = RefinementPropertyRegistry().build(
        source
    )

    row = result.iloc[0]

    assert row["property"] == (
        "parkinson_volatility_regime"
    )
    assert row["property_value"] == "high"
    assert row["family_count"] == 2
    assert row["mean_family_score"] == 0.4
