from src.research.candidate.previous_day_low_recovery_dimension_provider import (
    PreviousDayLowRecoveryDimensionProvider,
)


def test_previous_day_low_recovery_dimension_provider_returns_expected_dimension(
) -> None:
    provider = PreviousDayLowRecoveryDimensionProvider()

    assert provider.get_dimensions() == {
        "previous_day_low_recovery_distance_bucket": [
            "none",
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ],
    }


def test_previous_day_low_recovery_dimension_provider_returns_fresh_mapping(
) -> None:
    provider = PreviousDayLowRecoveryDimensionProvider()

    first = provider.get_dimensions()
    second = provider.get_dimensions()

    assert first is not second
    assert (
        first["previous_day_low_recovery_distance_bucket"]
        is not second["previous_day_low_recovery_distance_bucket"]
    )
