from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class ATRRegimeDimensionProvider(CandidateDimensionProvider):
    """
    Provides candidate dimensions for ATR volatility regimes.

    Expected candidate values:
        low, mid, high

    Observation-layer values may be mapped separately to:
        low_atr, mid_atr, high_atr
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "atr_regime": [
                "low",
                "mid",
                "high",
            ],
        }
