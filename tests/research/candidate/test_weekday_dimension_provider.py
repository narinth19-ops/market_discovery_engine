from src.research.candidate.weekday_dimension_provider import (
    WeekdayDimensionProvider,
)


def test_weekday_dimension_provider_returns_market_weekdays() -> None:
    provider = WeekdayDimensionProvider()

    dimensions = provider.get_dimensions()

    assert dimensions == {
        "weekday": [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
        ],
    }
