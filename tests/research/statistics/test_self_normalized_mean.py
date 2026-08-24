from __future__ import annotations

import math

import pytest

from src.research.statistics.self_normalized_mean import (
    SelfNormalizedMeanResult,
    SelfNormalizedMeanStatistic,
)


def test_self_normalized_mean_matches_hand_calculation() -> None:
    result = SelfNormalizedMeanStatistic().compute(
        [1.0, 2.0],
        lattice_length=2,
    )

    assert result == SelfNormalizedMeanResult(
        evaluable=True,
        statistic=pytest.approx(6.0 * math.sqrt(2.0)),
        score_mean=1.5,
        self_normalizer=0.0625,
        lattice_length=2,
        supported_count=2,
        reason=None,
    )


def test_self_normalized_mean_preserves_one_unsupported_gap() -> None:
    result = SelfNormalizedMeanStatistic().compute(
        [1.0, None, -1.0],
        lattice_length=3,
    )

    assert result.evaluable
    assert result.statistic == 0.0
    assert result.score_mean == 0.0
    assert result.self_normalizer == pytest.approx(2.0 / 9.0)
    assert result.supported_count == 2


def test_self_normalized_mean_preserves_multiple_gaps() -> None:
    result = SelfNormalizedMeanStatistic().compute(
        [None, 2.0, None, -1.0, None],
        lattice_length=5,
    )

    assert result.evaluable
    assert result.lattice_length == 5
    assert result.supported_count == 2


@pytest.mark.parametrize(
    "scores",
    [
        [0.0, 0.0, 0.0],
        [2.0, 2.0, 2.0],
        [-2.0, -2.0, -2.0],
    ],
)
def test_self_normalized_mean_marks_zero_normalizer_non_evaluable(
    scores: list[float],
) -> None:
    result = SelfNormalizedMeanStatistic().compute(
        scores,
        lattice_length=3,
    )

    assert not result.evaluable
    assert result.statistic is None
    assert result.self_normalizer == 0.0
    assert result.reason == "self_normalizer_not_positive"


def test_self_normalized_mean_is_positive_scale_invariant() -> None:
    method = SelfNormalizedMeanStatistic()

    base = method.compute(
        [1.0, None, 2.0, -1.0],
        lattice_length=4,
    )
    scaled = method.compute(
        [10.0, None, 20.0, -10.0],
        lattice_length=4,
    )

    assert base.statistic == pytest.approx(scaled.statistic)


def test_self_normalized_mean_changes_sign_under_negative_scale() -> None:
    method = SelfNormalizedMeanStatistic()

    positive = method.compute(
        [1.0, None, 2.0, -1.0],
        lattice_length=4,
    )
    negative = method.compute(
        [-1.0, None, -2.0, 1.0],
        lattice_length=4,
    )

    assert negative.statistic == pytest.approx(-positive.statistic)


def test_self_normalized_mean_is_deterministic() -> None:
    method = SelfNormalizedMeanStatistic()
    scores = [1.0, None, -0.5, 2.0]

    assert method.compute(
        scores,
        lattice_length=4,
    ) == method.compute(
        scores,
        lattice_length=4,
    )


@pytest.mark.parametrize(
    "invalid_value",
    [math.nan, math.inf, -math.inf],
)
def test_self_normalized_mean_rejects_non_finite_supported_score(
    invalid_value: float,
) -> None:
    with pytest.raises(
        ValueError,
        match="supported scores must be finite",
    ):
        SelfNormalizedMeanStatistic().compute(
            [1.0, invalid_value],
            lattice_length=2,
        )


def test_self_normalized_mean_requires_explicit_matching_lattice() -> None:
    with pytest.raises(
        ValueError,
        match="lattice_length must equal the score lattice length",
    ):
        SelfNormalizedMeanStatistic().compute(
            [1.0, None],
            lattice_length=3,
        )


def test_self_normalized_mean_requires_at_least_one_supported_score() -> None:
    with pytest.raises(
        ValueError,
        match="score lattice must contain a supported score",
    ):
        SelfNormalizedMeanStatistic().compute(
            [None, None],
            lattice_length=2,
        )
