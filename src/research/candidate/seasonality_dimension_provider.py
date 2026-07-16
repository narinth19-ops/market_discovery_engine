from __future__ import annotations

from src.research.candidate.dimension_provider import CandidateDimensionProvider


class SeasonalityDimensionProvider(CandidateDimensionProvider):
    """
    Provides candidate dimensions for calendar-based seasonality properties.

    Expected dataframe columns:
        hour_of_day
        hour_bucket
        day_of_month
        week_of_month
        month
    """

    def get_dimensions(self) -> dict[str, list[int]]:
        return {
            "hour_of_day": list(range(24)),
            "hour_bucket": list(range(6)),
            "day_of_month": list(range(1, 32)),
            "week_of_month": list(range(1, 6)),
            "month": list(range(1, 13)),
        }
