from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class PreviousDayLowRejectionDimensionProvider(
    CandidateDimensionProvider
):
    """
    Provides candidate dimensions for previous-day-low
    rejection observations.

    Expected dataframe column:
        previous_day_low_rejection

    Expected values:
        False, True
    """

    def get_dimensions(self) -> dict[str, list[bool]]:
        return {
            "previous_day_low_rejection": [
                False,
                True,
            ],
        }
