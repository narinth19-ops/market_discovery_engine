from __future__ import annotations

import pandas as pd
import pytest

from src.research.scoring.validated_edge_selection_policy import (
    ValidatedEdgeSelectionPolicy,
)


def _candidate(
    *,
    candidate: str = (
        "atr_regime=high"
        "__breakout_strength_bucket=Q4"
    ),
    historical_years: int = 10,
    historical_positive_ratio: float = 0.9,
    historical_sample_size: int = 20_000,
    effect_size: float = 0.03,
    adjusted_p_value: float = 0.01,
    forward_sample_size: int = 2_000,
    forward_mean_r: float = 0.03,
    forward_profit_factor: float = 1.08,
    positive_fold_ratio: float = 10 / 11,
    stability_score: float = 10 / 12,
    survival_years: int = 11,
    survival_mean_r: float = 0.03,
    survival_avg_profit_factor: float = 1.07,
) -> dict[str, object]:
    return {
        "candidate": candidate,
        "historical_years": historical_years,
        "historical_positive_ratio": (
            historical_positive_ratio
        ),
        "historical_sample_size": (
            historical_sample_size
        ),
        "effect_size": effect_size,
        "adjusted_p_value": adjusted_p_value,
        "forward_sample_size": forward_sample_size,
        "forward_mean_r": forward_mean_r,
        "forward_profit_factor": (
            forward_profit_factor
        ),
        "positive_fold_ratio": positive_fold_ratio,
        "stability_score": stability_score,
        "survival_years": survival_years,
        "survival_mean_r": survival_mean_r,
        "survival_avg_profit_factor": (
            survival_avg_profit_factor
        ),
    }


def test_policy_selects_candidate_meeting_all_requirements() -> None:
    frame = pd.DataFrame(
        [
            _candidate(),
        ]
    )

    result = (
        ValidatedEdgeSelectionPolicy()
        .select(frame)
    )

    assert result["candidate"].tolist() == [
        (
            "atr_regime=high"
            "__breakout_strength_bucket=Q4"
        )
    ]


@pytest.mark.parametrize(
    (
        "column",
        "value",
    ),
    [
        ("historical_years", 9),
        ("historical_positive_ratio", 0.79),
        ("historical_sample_size", 9_999),
        ("effect_size", 0.0),
        ("adjusted_p_value", 0.051),
        ("forward_sample_size", 999),
        ("forward_mean_r", 0.0),
        ("forward_profit_factor", 1.0),
        ("positive_fold_ratio", 0.79),
        ("stability_score", 0.74),
        ("survival_years", 10),
        ("survival_mean_r", 0.0),
        ("survival_avg_profit_factor", 1.0),
    ],
)
def test_policy_rejects_candidate_failing_requirement(
    column: str,
    value: object,
) -> None:
    row = _candidate()
    row[column] = value

    result = (
        ValidatedEdgeSelectionPolicy()
        .select(
            pd.DataFrame(
                [
                    row,
                ]
            )
        )
    )

    assert result.empty


def test_policy_accepts_exact_threshold_boundaries() -> None:
    frame = pd.DataFrame(
        [
            _candidate(
                historical_years=10,
                historical_positive_ratio=0.8,
                historical_sample_size=10_000,
                adjusted_p_value=0.05,
                forward_sample_size=1_000,
                positive_fold_ratio=0.8,
                stability_score=0.75,
                survival_years=11,
            ),
        ]
    )

    result = (
        ValidatedEdgeSelectionPolicy()
        .select(frame)
    )

    assert len(result) == 1


@pytest.mark.parametrize(
    "column",
    [
        "effect_size",
        "adjusted_p_value",
        "forward_mean_r",
        "forward_profit_factor",
        "positive_fold_ratio",
        "stability_score",
        "survival_mean_r",
        "survival_avg_profit_factor",
    ],
)
def test_policy_rejects_nan_required_metric(
    column: str,
) -> None:
    row = _candidate()
    row[column] = float("nan")

    result = (
        ValidatedEdgeSelectionPolicy()
        .select(
            pd.DataFrame(
                [
                    row,
                ]
            )
        )
    )

    assert result.empty


def test_policy_preserves_all_input_columns() -> None:
    frame = pd.DataFrame(
        [
            {
                **_candidate(),
                "extra_metric": 123.0,
            },
        ]
    )

    result = (
        ValidatedEdgeSelectionPolicy()
        .select(frame)
    )

    assert result.columns.tolist() == (
        frame.columns.tolist()
    )

    assert result.iloc[0]["extra_metric"] == 123.0


def test_policy_preserves_input_order() -> None:
    frame = pd.DataFrame(
        [
            _candidate(
                candidate=(
                    "atr_regime=high"
                    "__pdl_distance_bucket=above"
                ),
            ),
            _candidate(
                candidate=(
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
            ),
        ]
    )

    result = (
        ValidatedEdgeSelectionPolicy()
        .select(frame)
    )

    assert result["candidate"].tolist() == (
        frame["candidate"].tolist()
    )


def test_policy_rejects_missing_required_columns() -> None:
    frame = pd.DataFrame(
        [
            _candidate(),
        ]
    ).drop(
        columns=[
            "stability_score",
            "survival_mean_r",
        ]
    )

    with pytest.raises(
        ValueError,
        match=(
            "Missing required selection columns: "
            "stability_score, survival_mean_r"
        ),
    ):
        (
            ValidatedEdgeSelectionPolicy()
            .select(frame)
        )


def test_policy_does_not_mutate_input() -> None:
    frame = pd.DataFrame(
        [
            _candidate(),
        ]
    )

    original = frame.copy(
        deep=True
    )

    (
        ValidatedEdgeSelectionPolicy()
        .select(frame)
    )

    pd.testing.assert_frame_equal(
        frame,
        original,
    )
