from __future__ import annotations

import pandas as pd

from src.research.analysis.refinement_frontier_completeness_audit import (
    RefinementFrontierCompletenessAudit,
)


def test_build_frontier_completeness() -> None:
    hierarchy = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "child_pattern": [
                "pattern_a",
                "pattern_b",
            ],
        }
    )

    frontier = pd.DataFrame(
        {
            "root_property": [
                "property_a",
            ],
            "root_value": [
                "high",
            ],
            "child_property": [
                "property_b",
            ],
            "child_value": [
                "above",
            ],
        }
    )

    result = RefinementFrontierCompletenessAudit().build(
        hierarchy=hierarchy,
        frontier=frontier,
    )

    row = result.iloc[0]

    assert row["total_refinement_families"] == 2
    assert row["mapped_families"] == 2
    assert row["coverage_ratio"] == 1.0
