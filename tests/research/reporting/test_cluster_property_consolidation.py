from __future__ import annotations

import pandas as pd

from src.research.reporting.cluster_property_consolidation import (
    ClusterPropertyConsolidationReportBuilder,
)


def test_build_cluster_property_consolidation() -> None:
    source = pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001",
                "CLUSTER_0002",
            ],
            "cluster_rank": [
                1,
                2,
            ],
            "cluster_representative": [
                "breakout_strength_bucket=Q3",
                "breakout_strength_bucket=Q3__pdh_distance_bucket=below",
            ],
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "added_dimension": [
                "breakout_strength_bucket",
                "pdh_distance_bucket",
            ],
            "added_value": [
                "Q3",
                "below",
            ],
            "mean_yearly_r": [
                0.03,
                0.04,
            ],
            "positive_year_ratio": [
                1.0,
                0.9,
            ],
            "mean_profit_factor": [
                1.05,
                1.08,
            ],
            "expansion_stability_score": [
                1.0,
                0.8,
            ],
            "mean_posterior_lift": [
                3.0,
                2.5,
            ],
            "mean_support_reliability": [
                0.8,
                0.7,
            ],
        }
    )

    result = ClusterPropertyConsolidationReportBuilder().build(
        source
    )

    row = result.iloc[0]

    assert row["property"] == (
        "breakout_strength_bucket"
    )
    assert row["property_value"] == "Q3"
    assert row["cluster_count"] == 1
    assert row["family_count"] == 1
