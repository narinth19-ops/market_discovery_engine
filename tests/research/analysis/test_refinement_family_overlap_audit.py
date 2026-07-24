from __future__ import annotations

import pandas as pd
import pytest

from src.research.analysis.refinement_family_overlap_audit import (
    RefinementFamilyOverlapAudit,
)


def test_build_detects_family_overlap() -> None:
    source = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0001",
                "FAMILY_0002",
                "FAMILY_0002",
            ],
            "child_pattern": [
                "a",
                "b",
                "b",
                "c",
            ],
            "added_dimension": [
                "x",
                "x",
                "y",
                "y",
            ],
            "added_value": [
                "1",
                "1",
                "2",
                "2",
            ],
        }
    )

    result = RefinementFamilyOverlapAudit().build(
        source
    )

    row = result.iloc[0]

    assert row["shared_candidates"] == 1

    assert row["jaccard_similarity"] == pytest.approx(1 / 3)

    assert row["overlap_classification"] == (
        "low_overlap"
    )
