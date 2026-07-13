from __future__ import annotations

from src.research.candidate.defaults import (
    create_discovery_candidate_source,
    signal_filters_to_base_filters,
)


def test_discovery_source_uses_signal_filters_as_base_filters() -> None:
    signal_filters = [
        {
            "name": "atr_regime",
            "params": {
                "dimension": "atr_regime",
                "value": "high",
            },
        }
    ]

    source = create_discovery_candidate_source(
        dimensions={
            "session": [
                "Asia",
            ],
        },
        include_single_dimension=True,
        base_filters=signal_filters_to_base_filters(
            signal_filters
        ),
    )

    candidates = source.get_candidates()

    assert candidates[0].filters == {
        "session": "Asia",
        "atr_regime": "high",
    }
