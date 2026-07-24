from __future__ import annotations

import pandas as pd

from src.research.analysis.canonical_edge_map_summary import (
    CanonicalEdgeMapSummary,
)


def test_build_canonical_edge_map_summary() -> None:
    research = pd.DataFrame(
        {
            "family_id": ["FAMILY_0001"],
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q3"
            ],
            "base_candidate": [
                "breakout_strength_bucket=Q3"
            ],
            "added_dimension": [
                "atr_regime"
            ],
            "added_value": [
                "high"
            ],
            "representative_rank": [1],
            "incremental_edge_score": [0.05],
            "expansion_stability_score": [1.0],
            "mean_yearly_r": [0.04],
            "positive_year_ratio": [1.0],
            "worst_year_r": [0.001],
            "mean_profit_factor": [1.1],
            "mean_trades_per_year": [1000],
        }
    )

    overlap = pd.DataFrame(
        {
            "family_id": ["FAMILY_0001"],
            "matched_cluster_id": [
                "CLUSTER_0001"
            ],
            "matched_cluster_representative": [
                "breakout_strength_bucket=Q3"
            ],
            "jaccard_similarity": [0.5],
            "overlap_classification": [
                "cluster_overlap"
            ],
        }
    )

    validated_clusters = pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001"
            ],
            "cluster_rank": [1],
            "cluster_representative": [
                "breakout_strength_bucket=Q3"
            ],
            "cluster_size": [3],
        }
    )

    cluster_research = pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001"
            ],
            "mean_posterior_confidence": [0.4],
            "mean_posterior_lift": [3.0],
            "mean_support_reliability": [0.8],
            "mean_pattern_score": [0.6],
        }
    )

    result = CanonicalEdgeMapSummary().build(
        research,
        overlap,
        validated_clusters,
        cluster_research,
    )

    row = result.iloc[0]

    assert row["family_id"] == "FAMILY_0001"
    assert row["cluster_id"] == "CLUSTER_0001"
    assert row["overlap_classification"] == (
        "cluster_overlap"
    )
    assert row["mean_posterior_lift"] == 3.0


def test_build_keeps_cluster_identity_without_research_audit() -> None:
    from src.research.analysis.canonical_edge_map_summary import (
        CanonicalEdgeMapSummary,
    )

    research = pd.DataFrame(
        {
            "family_id": ["FAMILY_0034"],
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q2"
            ],
            "base_candidate": [
                "breakout_strength_bucket=Q2"
            ],
            "added_dimension": [
                "pdh_distance_bucket"
            ],
            "added_value": [
                "below"
            ],
            "incremental_edge_score": [0.026],
            "expansion_stability_score": [0.72],
            "mean_yearly_r": [0.038],
            "positive_year_ratio": [0.72],
            "worst_year_r": [-0.03],
            "mean_profit_factor": [1.09],
            "mean_trades_per_year": [1600],
        }
    )

    overlap = pd.DataFrame(
        {
            "family_id": ["FAMILY_0034"],
            "matched_cluster_id": [
                "CLUSTER_0034"
            ],
            "matched_cluster_representative": [
                "breakout_strength_bucket=Q2__pdh_distance_bucket=below"
            ],
            "jaccard_similarity": [0.5],
            "overlap_classification": [
                "cluster_overlap"
            ],
        }
    )

    validated_clusters = pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0034"
            ],
            "cluster_rank": [38],
            "cluster_representative": [
                "breakout_strength_bucket=Q2__pdh_distance_bucket=below"
            ],
            "cluster_size": [2],
        }
    )

    cluster_research = pd.DataFrame(
        columns=[
            "cluster_id",
            "mean_posterior_confidence",
            "mean_posterior_lift",
            "mean_support_reliability",
            "mean_pattern_score",
        ]
    )

    result = CanonicalEdgeMapSummary().build(
        research,
        overlap,
        validated_clusters,
        cluster_research,
    )

    row = result.iloc[0]

    assert row["cluster_id"] == (
        "CLUSTER_0034"
    )

    assert pd.isna(
        row["mean_posterior_lift"]
    )
