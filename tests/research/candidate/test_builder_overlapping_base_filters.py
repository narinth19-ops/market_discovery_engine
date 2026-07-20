from __future__ import annotations

from src.research.candidate.builder import CandidateBuilder
from src.research.candidate.generator import CandidateGenerator
from src.research.candidate.registry import (
    CandidateDimensionRegistry,
)


def test_builder_constrains_overlapping_dimension_to_base_filter_value(
) -> None:
    registry = CandidateDimensionRegistry()

    registry.register(
        "session",
        [
            "Asia",
            "London",
        ],
    )
    registry.register(
        "atr_regime",
        [
            "low",
            "mid",
            "high",
        ],
    )

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
        base_filters={
            "atr_regime": "high",
        },
    )

    candidates = builder.build(
        include_single_dimension=False,
        max_depth=2,
    )

    assert [
        candidate.name
        for candidate in candidates
    ] == [
        "session=Asia__atr_regime=high",
        "session=London__atr_regime=high",
    ]

    assert [
        candidate.filters
        for candidate in candidates
    ] == [
        {
            "session": "Asia",
            "atr_regime": "high",
        },
        {
            "session": "London",
            "atr_regime": "high",
        },
    ]


def test_builder_removes_duplicate_candidates_after_base_filter_merge(
) -> None:
    registry = CandidateDimensionRegistry()

    registry.register(
        "session",
        [
            "Asia",
        ],
    )
    registry.register(
        "weekday",
        [
            "Monday",
        ],
    )
    registry.register(
        "atr_regime",
        [
            "high",
        ],
    )

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
        base_filters={
            "atr_regime": "high",
        },
    )

    candidates = builder.build(
        include_single_dimension=False,
        max_depth=3,
    )

    names = [
        candidate.name
        for candidate in candidates
    ]

    assert len(names) == len(set(names))
