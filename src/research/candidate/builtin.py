from __future__ import annotations

from src.research.candidate.breakout_strength_dimension_provider import (
    BreakoutStrengthDimensionProvider,
)
from src.research.candidate.provider_registry import (
    CandidateDimensionProviderRegistry,
)
from src.research.candidate.seasonality_dimension_provider import (
    SeasonalityDimensionProvider,
)


def create_default_provider_registry(
) -> CandidateDimensionProviderRegistry:
    registry = CandidateDimensionProviderRegistry()

    registry.register(
        BreakoutStrengthDimensionProvider()
    )
    registry.register(
        SeasonalityDimensionProvider()
    )

    return registry
