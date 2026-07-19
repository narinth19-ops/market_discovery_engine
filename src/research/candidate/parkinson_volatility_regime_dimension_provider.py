from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class ParkinsonVolatilityRegimeDimensionProvider(
    CandidateDimensionProvider
):
    """
    Provides candidate dimensions for Parkinson-volatility regimes.

    The regime values are derived during walk-forward evaluation
    from training-only quantile boundaries of
    parkinson_volatility_20.
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "parkinson_volatility_regime": [
                "low",
                "normal",
                "high",
            ],
        }
