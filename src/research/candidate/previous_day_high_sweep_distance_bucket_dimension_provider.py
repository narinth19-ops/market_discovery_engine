from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class PreviousDayHighSweepDistanceBucketDimensionProvider(
    CandidateDimensionProvider
):
    """
    Provides candidate dimensions for previous-day-high
    sweep distance buckets.

    Expected dataframe column:
        previous_day_high_sweep_distance_bucket

    Expected values:
        none, Q1, Q2, Q3, Q4
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "previous_day_high_sweep_distance_bucket": [
                "none",
                "Q1",
                "Q2",
                "Q3",
                "Q4",
            ],
        }
