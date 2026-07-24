from __future__ import annotations

import pandas as pd

from src.research.analysis.refinement_family_robustness import (
    RefinementFamilyRobustness,
)


def test_build_family_robustness() -> None:
    hierarchy = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0001",
            ],
            "child_pattern": [
                "pattern_a",
                "pattern_b",
            ],
            "added_dimension": [
                "x",
                "x",
            ],
            "added_value": [
                "1",
                "1",
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "pattern_a",
                "pattern_a",
                "pattern_b",
            ],
            "test_year": [
                2020,
                2021,
                2020,
            ],
            "count": [
                100,
                100,
                50,
            ],
            "mean_r": [
                0.10,
                -0.02,
                0.05,
            ],
            "profit_factor": [
                1.2,
                0.9,
                1.1,
            ],
        }
    )

    result = RefinementFamilyRobustness().build(
        hierarchy=hierarchy,
        walk_forward=walk_forward,
    )

    row = result.iloc[0]

    assert row["candidate_count"] == 2
    assert row["years_tested"] == 2
    assert row["positive_year_ratio"] == 0.5
    assert row["worst_year_r"] == -0.02
