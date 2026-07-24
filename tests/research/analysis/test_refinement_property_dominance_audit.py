from __future__ import annotations

import pandas as pd

from src.research.analysis.refinement_property_dominance_audit import (
    RefinementPropertyDominanceAudit,
)


def test_build_detects_property_dominance() -> None:
    source = pd.DataFrame(
        {
            "property": [
                "A",
                "B",
            ],
            "property_value": [
                "high",
                "high",
            ],
            "family_count": [
                5,
                3,
            ],
            "mean_family_score": [
                0.5,
                0.3,
            ],
            "mean_yearly_r": [
                0.05,
                0.03,
            ],
            "mean_positive_year_ratio": [
                1.0,
                0.8,
            ],
            "mean_profit_factor": [
                1.1,
                1.05,
            ],
            "worst_family_year_r": [
                -0.01,
                -0.05,
            ],
            "property_rank": [
                1,
                2,
            ],
        }
    )

    result = RefinementPropertyDominanceAudit().build(
        source
    )

    row = result.iloc[0]

    assert row["property_a"] == "A"
    assert row["property_b"] == "B"
    assert row["classification"] == "dominates"
