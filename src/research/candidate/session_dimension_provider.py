from __future__ import annotations

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class SessionDimensionProvider(CandidateDimensionProvider):
    """
    Provides candidate dimensions for market session.

    Expected dataframe column:
        session

    Expected values:
        Asia, London, NewYork
    """

    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "session": [
                "Asia",
                "London",
                "NewYork",
            ],
        }
