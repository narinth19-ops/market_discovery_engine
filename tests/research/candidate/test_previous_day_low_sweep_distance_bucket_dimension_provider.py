from __future__ import annotations

from src.research.candidate.previous_day_low_sweep_distance_bucket_dimension_provider import (
    PreviousDayLowSweepDistanceBucketDimensionProvider,
)


def test_previous_day_low_sweep_distance_bucket_dimension_provider_returns_expected_dimension(
) -> None:
    provider = PreviousDayLowSweepDistanceBucketDimensionProvider()

    assert provider.get_dimensions() == {
        "previous_day_low_sweep_distance_bucket": [
            "none",
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ],
    }


def test_previous_day_low_sweep_distance_bucket_dimension_provider_returns_fresh_mapping(
) -> None:
    provider = PreviousDayLowSweepDistanceBucketDimensionProvider()

    first = provider.get_dimensions()
    second = provider.get_dimensions()

    assert first == second
    assert first is not second
    assert (
        first["previous_day_low_sweep_distance_bucket"]
        is not second["previous_day_low_sweep_distance_bucket"]
    )
