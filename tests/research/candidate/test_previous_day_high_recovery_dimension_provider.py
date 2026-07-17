from __future__ import annotations

from src.research.candidate.previous_day_high_recovery_dimension_provider import (
    PreviousDayHighRecoveryDimensionProvider,
)


def test_previous_day_high_recovery_dimension_provider_returns_expected_dimensions(
) -> None:
    provider = PreviousDayHighRecoveryDimensionProvider()

    assert provider.get_dimensions() == {
        "previous_day_high_recovery_distance_bucket": [
            "none",
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ],
    }


def test_previous_day_high_recovery_dimension_provider_returns_new_mapping_each_call(
) -> None:
    provider = PreviousDayHighRecoveryDimensionProvider()

    first = provider.get_dimensions()
    second = provider.get_dimensions()

    assert first == second
    assert first is not second
