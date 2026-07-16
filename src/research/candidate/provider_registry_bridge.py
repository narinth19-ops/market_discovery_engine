from __future__ import annotations

from src.research.candidate.provider_registry import (
    CandidateDimensionProviderRegistry,
)
from src.research.candidate.registry import (
    CandidateDimensionRegistry,
)


def build_candidate_dimension_registry_from_providers(
    provider_registry: CandidateDimensionProviderRegistry,
) -> CandidateDimensionRegistry:
    registry = CandidateDimensionRegistry()

    for name, values in (
        provider_registry.get_dimensions().items()
    ):
        registry.register(
            name,
            values,
        )

    return registry
