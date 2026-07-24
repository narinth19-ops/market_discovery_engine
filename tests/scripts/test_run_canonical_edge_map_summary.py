from __future__ import annotations

import pandas as pd

from scripts.run_canonical_edge_map_summary import run


def test_run_canonical_edge_map_summary(
    tmp_path,
) -> None:
    research_path = (
        tmp_path
        / "canonical_edge_research_summary.csv"
    )

    overlap_path = (
        tmp_path
        / "refinement_edge_cluster_overlap_audit.csv"
    )

    validated_cluster_path = (
        tmp_path
        / "validated_edge_clusters.csv"
    )

    cluster_research_path = (
        tmp_path
        / "edge_cluster_research_audit.csv"
    )

    output_path = (
        tmp_path
        / "canonical_edge_map_summary.csv"
    )

    pd.DataFrame(
        {
            "family_id": ["FAMILY_0001"],
            "candidate": ["atr_regime=high__breakout_strength_bucket=Q3"],
            "base_candidate": ["breakout_strength_bucket=Q3"],
            "added_dimension": ["atr_regime"],
            "added_value": ["high"],
            "incremental_edge_score": [0.05],
            "expansion_stability_score": [1.0],
            "mean_yearly_r": [0.04],
            "positive_year_ratio": [1.0],
            "worst_year_r": [0.001],
            "mean_profit_factor": [1.1],
            "mean_trades_per_year": [1000],
        }
    ).to_csv(
        research_path,
        index=False,
    )

    pd.DataFrame(
        {
            "family_id": ["FAMILY_0001"],
            "matched_cluster_id": ["CLUSTER_0001"],
            "matched_cluster_representative": [
                "breakout_strength_bucket=Q3"
            ],
            "jaccard_similarity": [0.5],
            "overlap_classification": [
                "cluster_overlap"
            ],
        }
    ).to_csv(
        overlap_path,
        index=False,
    )

    pd.DataFrame(
        {
            "cluster_id": ["CLUSTER_0001"],
            "cluster_rank": [1],
            "cluster_representative": [
                "breakout_strength_bucket=Q3"
            ],
            "cluster_size": [3],
        }
    ).to_csv(
        validated_cluster_path,
        index=False,
    )

    pd.DataFrame(
        {
            "cluster_id": ["CLUSTER_0001"],
            "mean_posterior_confidence": [0.4],
            "mean_posterior_lift": [3.0],
            "mean_support_reliability": [0.8],
            "mean_pattern_score": [0.6],
        }
    ).to_csv(
        cluster_research_path,
        index=False,
    )

    result = run(
        research_path=research_path,
        overlap_path=overlap_path,
        validated_cluster_path=validated_cluster_path,
        cluster_research_path=cluster_research_path,
        output_path=output_path,
    )

    assert len(result) == 1
    assert result.iloc[0]["cluster_id"] == (
        "CLUSTER_0001"
    )
    assert output_path.exists()
