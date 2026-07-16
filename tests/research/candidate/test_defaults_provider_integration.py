from __future__ import annotations

from src.research.candidate.defaults import (
    create_discovery_candidate_source,
)


def test_discovery_source_uses_default_provider_dimensions() -> None:
    source = create_discovery_candidate_source(
        include_single_dimension=True,
        max_depth=1,
    )

    candidates = source.get_candidates()

    candidate_filters = [
        candidate.filters
        for candidate in candidates
    ]

    assert {
        "breakout_strength_bucket": "Q1",
    } in candidate_filters
    assert {
        "hour_of_day": 0,
    } in candidate_filters
    assert {
        "month": 12,
    } in candidate_filters
