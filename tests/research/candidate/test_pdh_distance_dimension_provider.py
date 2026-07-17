from __future__ import annotations

from src.research.candidate.pdh_distance_dimension_provider import (
    PDHDistanceDimensionProvider,
)


def test_pdh_distance_provider_returns_expected_dimensions() -> None:
    provider = PDHDistanceDimensionProvider()

    assert provider.get_dimensions() == {
        "pdh_distance_bucket": [
            "below",
            "near",
            "above",
        ],
    }


def test_provider_returns_new_mapping_each_call() -> None:
    provider = PDHDistanceDimensionProvider()

    first = provider.get_dimensions()
    second = provider.get_dimensions()

    assert first == second
    assert first is not second
