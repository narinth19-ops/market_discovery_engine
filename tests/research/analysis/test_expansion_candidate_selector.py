from __future__ import annotations

import pandas as pd
import pytest

from src.research.analysis.expansion_candidate_selector import (
    ExpansionCandidateSelector,
    ExpansionCandidateSelectorConfig,
)


def make_registry() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "edge_id": [
                "EDGE_0001",
                "EDGE_0002",
                "EDGE_0003",
                "EDGE_0004",
            ],
            "candidate": [
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "atr_regime=high"
                    "__parkinson_volatility_regime=high"
                    "__pdh_distance_bucket=below"
                ),
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                    "__pdl_distance_bucket=above"
                ),
                (
                    "atr_regime=high"
                    "__session=Asia"
                    "__weekday=Wednesday"
                ),
            ],
        }
    )


def make_canonical_patterns() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "canonical_rank": [
                1,
                2,
                3,
                4,
            ],
            "pattern": [
                (
                    "breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "parkinson_volatility_regime=high"
                    "__pdh_distance_bucket=below"
                ),
                (
                    "breakout_strength_bucket=Q4"
                    "__pdl_distance_bucket=above"
                ),
                (
                    "session=Asia"
                    "__weekday=Wednesday"
                ),
            ],
        }
    )


def make_clusters() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001",
                "CLUSTER_0002",
                "CLUSTER_0003",
                "CLUSTER_0003",
            ],
            "canonical_rank": [
                1,
                2,
                3,
                4,
            ],
            "pattern": [
                (
                    "breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "parkinson_volatility_regime=high"
                    "__pdh_distance_bucket=below"
                ),
                (
                    "breakout_strength_bucket=Q4"
                    "__pdl_distance_bucket=above"
                ),
                (
                    "session=Asia"
                    "__weekday=Wednesday"
                ),
            ],
            "cluster_representative": [
                (
                    "breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "parkinson_volatility_regime=high"
                    "__pdh_distance_bucket=below"
                ),
                (
                    "breakout_strength_bucket=Q4"
                    "__pdl_distance_bucket=above"
                ),
                (
                    "breakout_strength_bucket=Q4"
                    "__pdl_distance_bucket=above"
                ),
            ],
            "cluster_size": [
                1,
                1,
                2,
                2,
            ],
            "similarity_to_representative": [
                1.0,
                1.0,
                1.0,
                0.50,
            ],
        }
    )


def make_contribution() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "feature": [
                "session=Asia",
                "weekday=Wednesday",
                "pdl_distance_bucket=above",
                "pdh_distance_bucket=below",
                "parkinson_volatility_regime=high",
                "breakout_strength_bucket=Q3",
                "breakout_strength_bucket=Q4",
            ],
            "candidate_count": [
                151,
                127,
                502,
                502,
                490,
                297,
                112,
            ],
            "significant_count": [
                71,
                53,
                181,
                181,
                206,
                120,
                53,
            ],
            "significant_ratio": [
                0.47,
                0.42,
                0.36,
                0.36,
                0.42,
                0.40,
                0.47,
            ],
            "mean_robustness": [
                79.0,
                59.0,
                67.0,
                65.0,
                64.0,
                53.0,
                55.0,
            ],
            "median_robustness": [
                75.0,
                56.0,
                66.0,
                64.0,
                59.0,
                54.0,
                52.0,
            ],
            "mean_pf": [
                1.05,
                1.09,
                1.05,
                1.05,
                1.07,
                1.07,
                1.09,
            ],
            "mean_r": [
                0.018,
                0.029,
                0.017,
                0.017,
                0.020,
                0.013,
                0.045,
            ],
            "mean_effect_size": [
                0.015,
                0.020,
                0.012,
                0.018,
                0.019,
                0.016,
                0.034,
            ],
            "mean_sample_size": [
                13590,
                8984,
                12903,
                12034,
                11571,
                7060,
                5729,
            ],
            "mean_adjusted_p": [
                0.21,
                0.24,
                0.28,
                0.25,
                0.24,
                0.25,
                0.19,
            ],
        }
    )


def make_robustness() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "robustness_rank": [
                1,
                2,
                3,
                4,
            ],
            "edge_id": [
                "EDGE_0001",
                "EDGE_0002",
                "EDGE_0003",
                "EDGE_0004",
            ],
            "candidate": [
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "atr_regime=high"
                    "__parkinson_volatility_regime=high"
                    "__pdh_distance_bucket=below"
                ),
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                    "__pdl_distance_bucket=above"
                ),
                (
                    "atr_regime=high"
                    "__session=Asia"
                    "__weekday=Wednesday"
                ),
            ],
            "composite_robustness_score": [
                0.95,
                0.85,
                0.75,
                0.70,
            ],
        }
    )


def make_dimension_universe() -> dict[str, tuple[str, ...]]:
    return {
        "session": (
            "Asia",
            "London",
            "NewYork",
        ),
        "weekday": (
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
        ),
        "range_compression_regime": (
            "compressed",
            "normal",
            "expanded",
        ),
        "parkinson_volatility_regime": (
            "low",
            "normal",
            "high",
        ),
        "breakout_strength_bucket": (
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ),
        "pdh_distance_bucket": (
            "below",
            "near",
            "above",
        ),
        "pdl_distance_bucket": (
            "below",
            "near",
            "above",
        ),
        "hour_bucket": (
            "0",
            "1",
            "2",
            "3",
            "4",
            "5",
        ),
    }


def make_selector(
    **config_overrides,
) -> ExpansionCandidateSelector:
    config_values = {
        "max_parent_candidates": 3,
        "max_parents_per_cluster": 1,
        "max_recommendations_per_parent": 2,
        "minimum_contribution_candidate_count": 100,
    }

    config_values.update(
        config_overrides
    )

    config = ExpansionCandidateSelectorConfig(
        **config_values,
    )

    return ExpansionCandidateSelector(
        config=config
    )


def test_select_returns_deterministic_output_schema() -> None:
    result = make_selector().select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    assert list(result.columns) == [
        "proposal_rank",
        "candidate",
        "priority_score",
        "robustness_rank",
        "composite_robustness_score",
        "cluster_id",
        "canonical_rank",
        "recommended_dimension",
        "recommended_value",
        "contribution_score",
        "selection_reason",
    ]


def test_select_limits_parent_candidates() -> None:
    result = make_selector(
        max_parent_candidates=2,
    ).select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    assert result["candidate"].nunique() <= 2


def test_select_limits_parents_per_cluster() -> None:
    result = make_selector(
        max_parent_candidates=4,
        max_parents_per_cluster=1,
    ).select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    parents_per_cluster = (
        result[
            [
                "candidate",
                "cluster_id",
            ]
        ]
        .drop_duplicates()
        .groupby("cluster_id")
        ["candidate"]
        .nunique()
    )

    assert parents_per_cluster.max() <= 1


def test_select_does_not_recommend_used_dimensions() -> None:
    result = make_selector().select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    for row in result.itertuples(index=False):
        used_dimensions = {
            component.split("=", maxsplit=1)[0]
            for component in row.candidate.split("__")
        }

        assert (
            row.recommended_dimension
            not in used_dimensions
        )


def test_select_recommendations_exist_in_dimension_universe() -> None:
    universe = make_dimension_universe()

    result = make_selector().select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=universe,
    )

    for row in result.itertuples(index=False):
        assert row.recommended_dimension in universe
        assert (
            row.recommended_value
            in universe[row.recommended_dimension]
        )


def test_select_uses_only_feature_values_with_enough_support() -> None:
    contribution = make_contribution()

    contribution.loc[
        contribution["feature"].eq(
            "weekday=Wednesday"
        ),
        "candidate_count",
    ] = 10

    result = make_selector(
        minimum_contribution_candidate_count=100,
    ).select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=contribution,
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    selected_features = set(
        result["recommended_dimension"]
        + "="
        + result["recommended_value"].astype(str)
    )

    assert "weekday=Wednesday" not in selected_features


def test_select_limits_recommendations_per_parent() -> None:
    result = make_selector(
        max_recommendations_per_parent=2,
    ).select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    recommendation_counts = (
        result.groupby("candidate")
        .size()
    )

    assert recommendation_counts.max() <= 2


def test_select_orders_higher_robustness_parent_first() -> None:
    result = make_selector(
        max_parent_candidates=4,
    ).select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    first_parent = result.iloc[0]["candidate"]

    assert first_parent == (
        "atr_regime=high"
        "__breakout_strength_bucket=Q3"
        "__parkinson_volatility_regime=high"
    )


def test_select_returns_unique_parent_feature_proposals() -> None:
    result = make_selector().select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    assert not result.duplicated(
        subset=[
            "candidate",
            "recommended_dimension",
            "recommended_value",
        ]
    ).any()


def test_select_canonicalizes_candidate_component_order() -> None:
    registry = make_registry()

    registry.loc[
        registry["edge_id"].eq("EDGE_0001"),
        "candidate",
    ] = (
        "parkinson_volatility_regime=high"
        "__atr_regime=high"
        "__breakout_strength_bucket=Q3"
    )

    result = make_selector().select(
        registry=registry,
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    assert (
        "atr_regime=high"
        "__breakout_strength_bucket=Q3"
        "__parkinson_volatility_regime=high"
    ) in set(result["candidate"])


def test_select_rejects_missing_registry_columns() -> None:
    with pytest.raises(
        ValueError,
        match="registry is missing required columns",
    ):
        make_selector().select(
            registry=pd.DataFrame(
                {
                    "candidate": [
                        "atr_regime=high"
                    ]
                }
            ),
            canonical_patterns=make_canonical_patterns(),
            clusters=make_clusters(),
            feature_contribution=make_contribution(),
            robustness_ranking=make_robustness(),
            dimension_universe=make_dimension_universe(),
        )


def test_select_rejects_missing_robustness_columns() -> None:
    with pytest.raises(
        ValueError,
        match=(
            "robustness ranking is missing required columns"
        ),
    ):
        make_selector().select(
            registry=make_registry(),
            canonical_patterns=make_canonical_patterns(),
            clusters=make_clusters(),
            feature_contribution=make_contribution(),
            robustness_ranking=pd.DataFrame(
                {
                    "candidate": [
                        "atr_regime=high"
                    ]
                }
            ),
            dimension_universe=make_dimension_universe(),
        )


def test_select_rejects_duplicate_registry_candidates() -> None:
    registry = pd.concat(
        [
            make_registry(),
            make_registry().iloc[[0]],
        ],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="registry contains duplicate candidate",
    ):
        make_selector().select(
            registry=registry,
            canonical_patterns=make_canonical_patterns(),
            clusters=make_clusters(),
            feature_contribution=make_contribution(),
            robustness_ranking=make_robustness(),
            dimension_universe=make_dimension_universe(),
        )


def test_select_rejects_duplicate_robustness_candidates() -> None:
    robustness = pd.concat(
        [
            make_robustness(),
            make_robustness().iloc[[0]],
        ],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match=(
            "robustness ranking contains duplicate candidate"
        ),
    ):
        make_selector().select(
            registry=make_registry(),
            canonical_patterns=make_canonical_patterns(),
            clusters=make_clusters(),
            feature_contribution=make_contribution(),
            robustness_ranking=robustness,
            dimension_universe=make_dimension_universe(),
        )


def test_select_returns_empty_frame_when_no_supported_feature_remains() -> None:
    result = make_selector(
        minimum_contribution_candidate_count=100000,
    ).select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=make_contribution(),
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    assert result.empty

    assert list(result.columns) == [
        "proposal_rank",
        "candidate",
        "priority_score",
        "robustness_rank",
        "composite_robustness_score",
        "cluster_id",
        "canonical_rank",
        "recommended_dimension",
        "recommended_value",
        "contribution_score",
        "selection_reason",
    ]


@pytest.mark.parametrize(
    (
        "field",
        "value",
        "message",
    ),
    [
        (
            "max_parent_candidates",
            0,
            "max_parent_candidates must be greater than zero",
        ),
        (
            "max_parents_per_cluster",
            0,
            "max_parents_per_cluster must be greater than zero",
        ),
        (
            "max_recommendations_per_parent",
            0,
            (
                "max_recommendations_per_parent "
                "must be greater than zero"
            ),
        ),
        (
            "minimum_contribution_candidate_count",
            0,
            (
                "minimum_contribution_candidate_count "
                "must be greater than zero"
            ),
        ),
    ],
)
def test_config_rejects_non_positive_limits(
    field: str,
    value: int,
    message: str,
) -> None:
    kwargs = {
        "max_parent_candidates": 3,
        "max_parents_per_cluster": 1,
        "max_recommendations_per_parent": 2,
        "minimum_contribution_candidate_count": 100,
    }

    kwargs[field] = value

    with pytest.raises(
        ValueError,
        match=message,
    ):
        ExpansionCandidateSelectorConfig(
            **kwargs,
        )


def test_select_accepts_feature_contribution_report_schema() -> None:
    contribution = pd.DataFrame(
        {
            "feature_family": [
                "session",
                "weekday",
                "parkinson_volatility_regime",
            ],
            "feature_value": [
                "Asia",
                "Wednesday",
                "high",
            ],
            "candidate_count": [
                151,
                127,
                490,
            ],
            "validated_count": [
                71,
                53,
                206,
            ],
            "validated_ratio": [
                0.47,
                0.42,
                0.42,
            ],
            "validated_ratio_percentile": [
                1.0,
                0.5,
                0.5,
            ],
            "mean_effect_size": [
                0.015,
                0.020,
                0.019,
            ],
            "effect_size_percentile": [
                0.5,
                1.0,
                0.75,
            ],
            "mean_profit_factor": [
                1.05,
                1.09,
                1.07,
            ],
            "mean_r": [
                0.018,
                0.029,
                0.020,
            ],
            "mean_stability_score": [
                0.80,
                0.78,
                0.85,
            ],
            "stability_percentile": [
                0.75,
                0.5,
                1.0,
            ],
            "mean_robustness_score": [
                79.0,
                59.0,
                64.0,
            ],
            "dominance_score": [
                0.35,
                0.26,
                0.42,
            ],
            "classification": [
                "alpha",
                "relative_alpha",
                "alpha",
            ],
        }
    )

    result = make_selector().select(
        registry=make_registry(),
        canonical_patterns=make_canonical_patterns(),
        clusters=make_clusters(),
        feature_contribution=contribution,
        robustness_ranking=make_robustness(),
        dimension_universe=make_dimension_universe(),
    )

    assert not result.empty

    selected_features = set(
        result["recommended_dimension"]
        + "="
        + result["recommended_value"].astype(str)
    )

    assert selected_features <= {
        "session=Asia",
        "weekday=Wednesday",
        "parkinson_volatility_regime=high",
    }
