from __future__ import annotations

from src.research.candidate.defaults import (
    create_discovery_candidate_source,
)


def test_discovery_candidate_source_accepts_base_filters() -> None:
    source = create_discovery_candidate_source(
        dimensions={
            "session": [
                "Asia",
            ],
        },
        include_single_dimension=True,
        base_filters={
            "atr_regime": "high",
        },
    )

    candidates = source.get_candidates()

    assert candidates[0].filters == {
        "session": "Asia",
        "atr_regime": "high",
    }
