from __future__ import annotations

from src.research.candidate.builder import (
    CandidateBuilder,
)
from src.research.candidate.generator import (
    CandidateGenerator,
)
from src.research.candidate.registry import (
    CandidateDimensionRegistry,
)


def test_builder_applies_base_filters() -> None:
    registry = CandidateDimensionRegistry()

    registry.register(
        "session",
        ["Asia"],
    )

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
        base_filters={
            "atr_regime": "high",
        },
    )

    candidates = builder.build(
        include_single_dimension=True,
    )

    assert candidates[0].filters == {
        "session": "Asia",
        "atr_regime": "high",
    }
