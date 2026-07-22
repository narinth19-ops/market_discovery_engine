import pandas as pd
import pytest

from src.research.candidate.walk_forward_candidate_filter import (
    WalkForwardCandidateFilter,
)


def test_apply_returns_all_observations_when_filters_are_empty() -> None:
    observations = pd.DataFrame(
        {
            "session": ["asia", "london"],
            "outcome_value": [1.0, -1.0],
        }
    )

    result = WalkForwardCandidateFilter().apply(
        observations=observations,
        filters={},
    )

    pd.testing.assert_frame_equal(
        result,
        observations,
    )

    assert result is not observations


def test_apply_filters_multiple_dimensions() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "asia",
                "asia",
                "london",
            ],
            "weekday": [
                "Monday",
                "Tuesday",
                "Monday",
            ],
            "outcome_value": [
                1.0,
                0.0,
                -1.0,
            ],
        }
    )

    result = WalkForwardCandidateFilter().apply(
        observations=observations,
        filters={
            "session": "Asia",
            "weekday": "Monday",
        },
    )

    expected = observations.iloc[[0]]

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


@pytest.mark.parametrize(
    ("candidate_value", "stored_value"),
    [
        ("Asia", "asia"),
        ("London", "london"),
        ("NewYork", "new_york"),
    ],
)
def test_apply_normalizes_session_values(
    candidate_value: str,
    stored_value: str,
) -> None:
    observations = pd.DataFrame(
        {
            "session": [
                stored_value,
                "other",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
        }
    )

    result = WalkForwardCandidateFilter().apply(
        observations=observations,
        filters={
            "session": candidate_value,
        },
    )

    expected = observations.iloc[[0]]

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


@pytest.mark.parametrize(
    ("candidate_value", "stored_value"),
    [
        ("low", "low_atr"),
        ("mid", "mid_atr"),
        ("high", "high_atr"),
    ],
)
def test_apply_normalizes_atr_regime_values(
    candidate_value: str,
    stored_value: str,
) -> None:
    observations = pd.DataFrame(
        {
            "atr_regime": [
                stored_value,
                "other",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
        }
    )

    result = WalkForwardCandidateFilter().apply(
        observations=observations,
        filters={
            "atr_regime": candidate_value,
        },
    )

    expected = observations.iloc[[0]]

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_apply_preserves_range_compression_value() -> None:
    observations = pd.DataFrame(
        {
            "range_compression_regime": [
                "compressed",
                "normal",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
        }
    )

    result = WalkForwardCandidateFilter().apply(
        observations=observations,
        filters={
            "range_compression_regime": "compressed",
        },
    )

    expected = observations.iloc[[0]]

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_apply_preserves_parkinson_volatility_value() -> None:
    observations = pd.DataFrame(
        {
            "parkinson_volatility_regime": [
                "high",
                "normal",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
        }
    )

    result = WalkForwardCandidateFilter().apply(
        observations=observations,
        filters={
            "parkinson_volatility_regime": "high",
        },
    )

    expected = observations.iloc[[0]]

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_apply_raises_key_error_for_missing_dimension() -> None:
    observations = pd.DataFrame(
        {
            "session": ["asia"],
            "outcome_value": [1.0],
        }
    )

    with pytest.raises(
        KeyError,
        match="atr_regime",
    ):
        WalkForwardCandidateFilter().apply(
            observations=observations,
            filters={
                "atr_regime": "high",
            },
        )


def test_apply_does_not_mutate_input() -> None:
    observations = pd.DataFrame(
        {
            "session": ["asia", "london"],
            "outcome_value": [1.0, -1.0],
        }
    )

    original = observations.copy(
        deep=True,
    )

    WalkForwardCandidateFilter().apply(
        observations=observations,
        filters={
            "session": "Asia",
        },
    )

    pd.testing.assert_frame_equal(
        observations,
        original,
    )
