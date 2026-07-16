from src.research.candidate.seasonality_dimension_provider import (
    SeasonalityDimensionProvider,
)


def test_seasonality_dimension_provider_returns_calendar_dimensions() -> None:
    provider = SeasonalityDimensionProvider()

    dimensions = provider.get_dimensions()

    assert dimensions == {
        "hour_of_day": list(range(24)),
        "hour_bucket": list(range(6)),
        "day_of_month": list(range(1, 32)),
        "week_of_month": list(range(1, 6)),
        "month": list(range(1, 13)),
    }
