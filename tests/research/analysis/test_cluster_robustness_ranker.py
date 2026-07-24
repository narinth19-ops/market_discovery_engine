import pandas as pd
import pytest

from src.research.analysis.cluster_robustness_ranker import (
    ClusterRobustnessRanker,
)


def test_cluster_ranker_prioritizes_robustness_over_return():
    source = pd.DataFrame(
        [
            {
                "cluster_id": "CLUSTER_A",
                "cluster_representative": "high_return_low_stability",
                "family_id": "FAMILY_1",
                "mean_yearly_r": 0.10,
                "positive_year_ratio": 0.60,
                "worst_year_r": -0.08,
                "expansion_stability_score": 0.50,
                "mean_posterior_confidence": 0.20,
                "mean_posterior_lift": 1.5,
                "mean_support_reliability": 0.50,
                "jaccard_similarity": 0.80,
                "mean_profit_factor": 1.05,
            },
            {
                "cluster_id": "CLUSTER_B",
                "cluster_representative": "lower_return_high_stability",
                "family_id": "FAMILY_2",
                "mean_yearly_r": 0.05,
                "positive_year_ratio": 1.00,
                "worst_year_r": 0.01,
                "expansion_stability_score": 1.00,
                "mean_posterior_confidence": 0.40,
                "mean_posterior_lift": 3.0,
                "mean_support_reliability": 0.80,
                "jaccard_similarity": 0.50,
                "mean_profit_factor": 1.08,
            },
        ]
    )

    result = ClusterRobustnessRanker().rank(source)

    assert result.iloc[0]["cluster_id"] == "CLUSTER_B"


def test_cluster_ranker_exports_auditable_components():
    source = pd.DataFrame(
        [
            {
                "cluster_id": "CLUSTER_A",
                "cluster_representative": "example",
                "family_id": "FAMILY_1",
                "mean_yearly_r": 0.03,
                "positive_year_ratio": 1.0,
                "worst_year_r": 0.0,
                "expansion_stability_score": 1.0,
                "mean_posterior_confidence": 0.3,
                "mean_posterior_lift": 3.0,
                "mean_support_reliability": 0.8,
                "jaccard_similarity": 0.5,
                "mean_profit_factor": 1.05,
            }
        ]
    )

    result = ClusterRobustnessRanker().rank(source)

    expected = {
        "cluster_score",
        "temporal_score",
        "evidence_score",
        "support_score",
        "independence_score",
        "effect_score",
    }

    assert expected.issubset(result.columns)


def test_cluster_ranker_requires_columns():
    with pytest.raises(ValueError):
        ClusterRobustnessRanker().rank(
            pd.DataFrame()
        )
