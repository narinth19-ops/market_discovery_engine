from __future__ import annotations

import pandas as pd
import pytest

from src.research.analysis.validated_edge_robustness_ranker import (
    ValidatedEdgeRobustnessRanker,
)


def _registry() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "edge_id": [
                "EDGE_001",
                "EDGE_002",
                "EDGE_003",
            ],
            "candidate": [
                "atr_regime=high__session=Asia",
                "atr_regime=high__session=London",
                "atr_regime=high__session=NewYork",
            ],
            "historical_positive_ratio": [
                1.0,
                0.9,
                0.8,
            ],
            "historical_mean_r": [
                0.030,
                0.020,
                0.010,
            ],
            "historical_mean_profit_factor": [
                1.10,
                1.07,
                1.03,
            ],
            "forward_mean_r": [
                0.040,
                0.025,
                0.005,
            ],
            "forward_profit_factor": [
                1.12,
                1.08,
                1.01,
            ],
            "effect_size": [
                0.040,
                0.025,
                0.010,
            ],
            "adjusted_p_value": [
                0.0001,
                0.0100,
                0.0400,
            ],
            "stability_score": [
                1.0,
                0.9,
                0.82,
            ],
            "worst_fold_outcome": [
                0.010,
                -0.005,
                -0.040,
            ],
            "survival_robustness_score": [
                12.5,
                11.8,
                11.3,
            ],
        }
    )


def test_ranker_returns_expected_columns() -> None:
    result = ValidatedEdgeRobustnessRanker().rank(
        _registry()
    )

    assert list(result.columns) == [
        "robustness_rank",
        "edge_id",
        "candidate",
        "historical_consistency_score",
        "historical_return_score",
        "historical_profit_factor_score",
        "forward_return_score",
        "forward_profit_factor_score",
        "effect_size_score",
        "statistical_significance_score",
        "stability_score_normalized",
        "worst_fold_score",
        "survival_score",
        "composite_robustness_score",
    ]


def test_ranker_orders_stronger_edge_first() -> None:
    result = ValidatedEdgeRobustnessRanker().rank(
        _registry()
    )

    assert result.iloc[0]["edge_id"] == "EDGE_001"
    assert result.iloc[-1]["edge_id"] == "EDGE_003"

    assert result[
        "composite_robustness_score"
    ].is_monotonic_decreasing


def test_ranker_assigns_deterministic_ranks() -> None:
    result = ValidatedEdgeRobustnessRanker().rank(
        _registry()
    )

    assert result["robustness_rank"].tolist() == [
        1,
        2,
        3,
    ]


def test_ranker_scores_are_bounded() -> None:
    result = ValidatedEdgeRobustnessRanker().rank(
        _registry()
    )

    score_columns = [
        column
        for column in result.columns
        if column.endswith("_score")
        or column == "stability_score_normalized"
    ]

    for column in score_columns:
        assert result[column].between(
            0.0,
            1.0,
        ).all()


def test_ranker_rewards_lower_adjusted_p_value() -> None:
    frame = _registry()

    result = ValidatedEdgeRobustnessRanker().rank(
        frame
    ).set_index("edge_id")

    assert (
        result.loc[
            "EDGE_001",
            "statistical_significance_score",
        ]
        >
        result.loc[
            "EDGE_003",
            "statistical_significance_score",
        ]
    )


def test_ranker_rewards_better_worst_fold() -> None:
    result = ValidatedEdgeRobustnessRanker().rank(
        _registry()
    ).set_index("edge_id")

    assert (
        result.loc[
            "EDGE_001",
            "worst_fold_score",
        ]
        >
        result.loc[
            "EDGE_003",
            "worst_fold_score",
        ]
    )


def test_ranker_rejects_missing_required_columns() -> None:
    frame = _registry().drop(
        columns=["forward_mean_r"]
    )

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        ValidatedEdgeRobustnessRanker().rank(
            frame
        )


def test_ranker_rejects_duplicate_edge_ids() -> None:
    frame = _registry()
    frame.loc[1, "edge_id"] = "EDGE_001"

    with pytest.raises(
        ValueError,
        match="duplicate edge_id",
    ):
        ValidatedEdgeRobustnessRanker().rank(
            frame
        )


def test_ranker_rejects_duplicate_candidates() -> None:
    frame = _registry()
    frame.loc[
        1,
        "candidate",
    ] = frame.loc[
        0,
        "candidate",
    ]

    with pytest.raises(
        ValueError,
        match="duplicate candidate",
    ):
        ValidatedEdgeRobustnessRanker().rank(
            frame
        )


def test_ranker_rejects_non_finite_values() -> None:
    frame = _registry()
    frame.loc[
        0,
        "effect_size",
    ] = float("inf")

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        ValidatedEdgeRobustnessRanker().rank(
            frame
        )


def test_ranker_rejects_empty_registry() -> None:
    with pytest.raises(
        ValueError,
        match="must not be empty",
    ):
        ValidatedEdgeRobustnessRanker().rank(
            _registry().iloc[0:0]
        )


def test_ranker_requires_weights_to_sum_to_one() -> None:
    with pytest.raises(
        ValueError,
        match="weights must sum to 1.0",
    ):
        ValidatedEdgeRobustnessRanker(
            historical_consistency_weight=0.50,
            historical_return_weight=0.50,
            historical_profit_factor_weight=0.50,
            forward_return_weight=0.50,
            forward_profit_factor_weight=0.50,
            effect_size_weight=0.50,
            statistical_significance_weight=0.50,
            stability_weight=0.50,
            worst_fold_weight=0.50,
            survival_weight=0.50,
        )


def test_ranker_rejects_negative_weight() -> None:
    with pytest.raises(
        ValueError,
        match="weights must be non-negative",
    ):
        ValidatedEdgeRobustnessRanker(
            historical_consistency_weight=-0.10,
            historical_return_weight=0.20,
            historical_profit_factor_weight=0.10,
            forward_return_weight=0.15,
            forward_profit_factor_weight=0.10,
            effect_size_weight=0.10,
            statistical_significance_weight=0.10,
            stability_weight=0.10,
            worst_fold_weight=0.10,
            survival_weight=0.15,
        )
