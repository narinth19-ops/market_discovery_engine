from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class WeekdayDimensionProvider(CandidateDimensionProvider):
    """
    Provides candidate dimensions for market weekdays.

    Expected dataframe column:
        weekday

    Expected values:
        Monday, Tuesday, Wednesday, Thursday, Friday
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "weekday": [
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "Friday",
            ],
        }
