from __future__ import annotations

import pandas as pd

from scripts.run_refinement_edge_cluster_overlap_audit import run


def test_run_refinement_edge_cluster_overlap_audit(
    tmp_path,
) -> None:
    refinement_path = (
        tmp_path
        / "canonical_edge_representative_registry.csv"
    )

    cluster_path = (
        tmp_path
        / "validated_edge_clusters.csv"
    )

    output_path = (
        tmp_path
        / "refinement_edge_cluster_overlap_audit.csv"
    )

    pd.DataFrame(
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
    ).to_csv(
        refinement_path,
        index=False,
    )

    pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001",
            ],
            "cluster_representative": [
                "breakout_strength_bucket=Q3__parkinson_volatility_regime=high",
            ],
        }
    ).to_csv(
        cluster_path,
        index=False,
    )

    result = run(
        refinement_path=refinement_path,
        cluster_path=cluster_path,
        output_path=output_path,
    )

    assert len(result) == 1
    assert result.iloc[0]["matched_cluster_id"] == (
        "CLUSTER_0001"
    )
    assert output_path.exists()
