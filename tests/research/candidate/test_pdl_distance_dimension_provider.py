from __future__ import annotations

from src.research.candidate.pdl_distance_dimension_provider import (
    PDLDistanceDimensionProvider,
)


def test_pdl_distance_dimension_provider_returns_expected_dimensions() -> None:
    provider = PDLDistanceDimensionProvider()

    assert provider.get_dimensions() == {
        "pdl_distance_bucket": [
            "below",
            "near",
            "above",
        ],
    }
