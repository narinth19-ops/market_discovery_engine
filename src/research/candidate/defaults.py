from __future__ import annotations

from typing import Any, Mapping

from src.research.candidate.builder import CandidateBuilder
from src.research.candidate.generator import Candidate
from src.research.candidate.generator import CandidateGenerator
from src.research.candidate.registry import CandidateDimensionRegistry
from src.research.candidate.source import (
    CandidateSource,
    DiscoveryCandidateSource,
    StaticCandidateSource,
)


def signal_filters_to_base_filters(
    signal_filters: list[dict],
) -> dict[str, object]:
    base_filters: dict[str, object] = {}

    for signal_filter in signal_filters:
        params = signal_filter.get(
            "params",
            {},
        )

        dimension = params.get(
            "dimension"
        )

        value = params.get(
            "value"
        )

        if dimension is None or value is None:
            raise ValueError(
                "Signal filter requires dimension and value"
            )

        base_filters[dimension] = value

    return base_filters


def create_static_candidate_source(
    candidates: list[Candidate],
) -> CandidateSource:
    return StaticCandidateSource(candidates)


def create_discovery_candidate_source(
    dimensions: dict[str, list[str]],
    *,
    include_single_dimension: bool = False,
    max_depth: int | None = None,
    base_filters: Mapping[str, Any] | None = None,
) -> CandidateSource:
    registry = CandidateDimensionRegistry()

    for name, values in dimensions.items():
        registry.register(name, values)

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
        base_filters=base_filters or {},
    )

    return DiscoveryCandidateSource(
        builder=builder,
        include_single_dimension=include_single_dimension,
        max_depth=max_depth,
    )
