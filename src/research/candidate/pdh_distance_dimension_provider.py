from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class PDHDistanceDimensionProvider(
    CandidateDimensionProvider
):
    """
    Provides candidate dimensions for previous-day-high
    ATR-normalized distance buckets.

    Expected dataframe column:
        pdh_distance_bucket

    Expected values:
        below, near, above
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "pdh_distance_bucket": [
                "below",
                "near",
                "above",
            ],
        }
