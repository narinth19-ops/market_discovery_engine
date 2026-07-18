from __future__ import annotations

import pandas as pd

from src.research.candidate.filters import (
    CandidateFilter,
)
from src.research.candidate.generator import (
    Candidate,
)
from src.research.observations.repository import (
    ObservationCacheRepository,
)


class CandidateOutcomeExtractor:
    """
    Extract candidate-specific outcome values
    from observation cache.

    This component only extracts raw outcomes.
    Statistical validation is handled separately.
    """

    def __init__(
        self,
        candidate_filter: CandidateFilter | None = None,
    ) -> None:
        self._candidate_filter = (
            candidate_filter
            or CandidateFilter()
        )

    def extract(
        self,
        candidate: Candidate,
        repository: ObservationCacheRepository,
    ) -> pd.Series:
        values: list[float] = []

        for _, observations in repository.iter_years():
            filtered = self._candidate_filter.apply(
                observations,
                candidate.filters,
            )

            if "outcome_value" not in filtered.columns:
                raise ValueError(
                    "Missing required column: outcome_value"
                )

            values.extend(
                filtered["outcome_value"]
                .dropna()
                .tolist()
            )

        return pd.Series(
            values,
            dtype=float,
        )
