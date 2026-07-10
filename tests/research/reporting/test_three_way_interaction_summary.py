from __future__ import annotations

import pandas as pd
import pytest

from src.research.reporting.three_way_interaction_summary import (
    ThreeWayInteractionSummary,
)


def test_build_returns_only_three_way_candidates() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
                (
                    "session=London"
                    "__weekday=Wednesday"
                    "__atr_regime=high"
                ),
                (
                    "session=London"
                    "__weekday=Wednesday"
                    "__atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
            ],
            "fold_count": [10, 10, 10],
            "positive_fold_ratio": [0.8, 1.0, 1.0],
            "mean_outcome": [0.01, 0.03, 0.04],
            "stability_score": [0.8, 1.0, 1.0],
        }
    )

    result = ThreeWayInteractionSummary().build(source)

    assert len(result) == 1

    row = result.iloc[0]

    assert row["candidate"] == (
        "session=London"
        "__weekday=Wednesday"
        "__atr_regime=high"
    )
    assert row["interaction_depth"] == 3


def test_build_extracts_dimensions_and_values() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Wednesday"
                    "__atr_regime=high"
                ),
            ],
            "fold_count": [10],
            "positive_fold_ratio": [1.0],
            "mean_outcome": [0.03],
            "stability_score": [1.0],
        }
    )

    result = ThreeWayInteractionSummary().build(source)

    row = result.iloc[0]

    assert row["dimension_1"] == "session"
    assert row["value_1"] == "London"

    assert row["dimension_2"] == "weekday"
    assert row["value_2"] == "Wednesday"

    assert row["dimension_3"] == "atr_regime"
    assert row["value_3"] == "high"


def test_build_creates_all_two_way_parents() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Wednesday"
                    "__atr_regime=high"
                ),
            ],
            "fold_count": [10],
            "positive_fold_ratio": [1.0],
            "mean_outcome": [0.03],
            "stability_score": [1.0],
        }
    )

    result = ThreeWayInteractionSummary().build(source)

    row = result.iloc[0]

    assert row["parent_12"] == (
        "session=London"
        "__weekday=Wednesday"
    )
    assert row["parent_13"] == (
        "session=London"
        "__atr_regime=high"
    )
    assert row["parent_23"] == (
        "weekday=Wednesday"
        "__atr_regime=high"
    )


def test_build_preserves_requested_metrics() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Wednesday"
                    "__atr_regime=high"
                ),
            ],
            "fold_count": [10],
            "positive_fold_ratio": [0.9],
            "mean_outcome": [0.025],
            "median_outcome": [0.020],
            "min_fold_outcome": [-0.005],
            "fold_coverage_ratio": [1.0],
            "stability_score": [0.9],
        }
    )

    result = ThreeWayInteractionSummary().build(source)

    row = result.iloc[0]

    assert row["fold_count"] == 10
    assert row["positive_fold_ratio"] == pytest.approx(0.9)
    assert row["mean_outcome"] == pytest.approx(0.025)
    assert row["median_outcome"] == pytest.approx(0.020)
    assert row["min_fold_outcome"] == pytest.approx(-0.005)
    assert row["fold_coverage_ratio"] == pytest.approx(1.0)
    assert row["stability_score"] == pytest.approx(0.9)


def test_build_sorts_by_stability_then_mean_outcome() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "session=Asia__weekday=Monday__atr_regime=high",
                "session=London__weekday=Wednesday__atr_regime=high",
                "session=NewYork__weekday=Tuesday__atr_regime=high",
            ],
            "fold_count": [10, 10, 10],
            "positive_fold_ratio": [0.8, 1.0, 1.0],
            "mean_outcome": [0.05, 0.02, 0.03],
            "stability_score": [0.8, 1.0, 1.0],
        }
    )

    result = ThreeWayInteractionSummary().build(source)

    assert result["candidate"].tolist() == [
        "session=NewYork__weekday=Tuesday__atr_regime=high",
        "session=London__weekday=Wednesday__atr_regime=high",
        "session=Asia__weekday=Monday__atr_regime=high",
    ]


def test_build_rejects_missing_candidate_column() -> None:
    source = pd.DataFrame(
        {
            "mean_outcome": [0.01],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        ThreeWayInteractionSummary().build(source)


def test_build_rejects_malformed_candidate() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "session=London__weekday",
            ],
            "mean_outcome": [0.01],
        }
    )

    with pytest.raises(
        ValueError,
        match="Malformed candidate condition",
    ):
        ThreeWayInteractionSummary().build(source)


def test_build_does_not_mutate_input() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "session=London__weekday=Wednesday__atr_regime=high",
            ],
            "mean_outcome": [0.03],
            "stability_score": [1.0],
        }
    )

    original = source.copy(deep=True)

    ThreeWayInteractionSummary().build(source)

    pd.testing.assert_frame_equal(
        source,
        original,
    )
