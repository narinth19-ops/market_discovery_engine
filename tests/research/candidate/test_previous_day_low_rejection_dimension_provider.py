from __future__ import annotations

from src.research.candidate.previous_day_low_rejection_dimension_provider import (
    PreviousDayLowRejectionDimensionProvider,
)


def test_previous_day_low_rejection_dimension_provider() -> None:
    provider = PreviousDayLowRejectionDimensionProvider()

    assert provider.get_dimensions() == {
        "previous_day_low_rejection": [
            False,
            True,
        ],
    }
