from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class PDLDistanceDimensionProvider(
    CandidateDimensionProvider
):
    """
    Provides candidate dimensions for previous-day-low
    ATR-normalized distance buckets.

    Expected dataframe column:
        pdl_distance_bucket

    Expected values:
        below, near, above
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "pdl_distance_bucket": [
                "below",
                "near",
                "above",
            ],
        }
