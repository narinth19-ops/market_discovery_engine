from __future__ import annotations

import pandas as pd

from src.research.analysis.refinement_edge_cluster_overlap_audit import (
    RefinementEdgeClusterOverlapAudit,
)


def test_build_refinement_edge_cluster_overlap_audit() -> None:
    refinement = pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
            ],
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q3__parkinson_volatility_regime=high",
            ],
            "incremental_edge_score": [
                0.05,
            ],
            "mean_yearly_r": [
                0.04,
            ],
        }
    )

    clusters = pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001",
            ],
            "cluster_representative": [
                "breakout_strength_bucket=Q3__parkinson_volatility_regime=high",
            ],
        }
    )

    result = RefinementEdgeClusterOverlapAudit().build(
        refinement,
        clusters,
    )

    row = result.iloc[0]

    assert row["family_id"] == "FAMILY_0001"
    assert row["matched_cluster_id"] == "CLUSTER_0001"
    assert row["overlap_classification"] == "cluster_overlap"
    assert row["jaccard_similarity"] == 2 / 3
