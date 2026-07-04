from __future__ import annotations

from src.research.candidate.builder import CandidateBuilder
from src.research.candidate.generator import Candidate
from src.research.candidate.generator import CandidateGenerator
from src.research.candidate.registry import CandidateDimensionRegistry
from src.research.candidate.source import (
    CandidateSource,
    DiscoveryCandidateSource,
    StaticCandidateSource,
)


def create_static_candidate_source(
    candidates: list[Candidate],
) -> CandidateSource:
    return StaticCandidateSource(candidates)


def create_discovery_candidate_source(
    dimensions: dict[str, list[str]],
    *,
    include_single_dimension: bool = False,
    max_depth: int | None = None,
) -> CandidateSource:
    registry = CandidateDimensionRegistry()

    for name, values in dimensions.items():
        registry.register(name, values)

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
    )

    return DiscoveryCandidateSource(
        builder=builder,
        include_single_dimension=include_single_dimension,
        max_depth=max_depth,
    )
