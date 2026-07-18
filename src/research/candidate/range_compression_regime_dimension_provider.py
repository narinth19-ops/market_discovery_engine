from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class RangeCompressionRegimeDimensionProvider(
    CandidateDimensionProvider
):
    """
    Provides candidate dimensions for range-compression regimes.

    The regime values are derived during walk-forward evaluation
    from training-only quantile boundaries of
    range_compression_ratio_20.
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "range_compression_regime": [
                "compressed",
                "normal",
                "expanded",
            ],
        }
