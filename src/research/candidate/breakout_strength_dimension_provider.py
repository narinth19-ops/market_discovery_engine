from __future__ import annotations

from src.research.candidate.dimension_provider import CandidateDimensionProvider


class BreakoutStrengthDimensionProvider(CandidateDimensionProvider):
    """
    Provides candidate dimensions for breakout strength quantile buckets.

    Expected dataframe column:
        breakout_strength_bucket

    Expected values:
        Q1, Q2, Q3, Q4
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "breakout_strength_bucket": ["Q1", "Q2", "Q3", "Q4"]
        }
