import pytest

from src.research.statistics.effect_size import (
    OneSampleEffectSize,
)


def test_calculates_one_sample_effect_size_against_zero() -> None:
    calculator = OneSampleEffectSize()

    effect_size = calculator.calculate(
        outcomes=[
            1.0,
            2.0,
            3.0,
        ],
    )

    assert effect_size == pytest.approx(2.0)


def test_rejects_zero_standard_deviation() -> None:
    calculator = OneSampleEffectSize()

    with pytest.raises(
        ValueError,
        match="outcomes standard deviation invalid",
    ):
        calculator.calculate(
            outcomes=[
                1.0,
                1.0,
            ],
        )


def test_rejects_zero_standard_deviation() -> None:
    calculator = OneSampleEffectSize()

    with pytest.raises(
        ValueError,
        match="outcomes standard deviation invalid",
    ):
        calculator.calculate(
            outcomes=[
                1.0,
                1.0,
            ],
        )
