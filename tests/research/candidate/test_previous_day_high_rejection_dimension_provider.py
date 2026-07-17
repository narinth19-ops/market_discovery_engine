from __future__ import annotations

from src.research.candidate.previous_day_high_rejection_dimension_provider import (
    PreviousDayHighRejectionDimensionProvider,
)


def test_previous_day_high_rejection_dimension_provider() -> None:
    provider = PreviousDayHighRejectionDimensionProvider()

    assert provider.get_dimensions() == {
        "previous_day_high_rejection": [
            False,
            True,
        ],
    }
