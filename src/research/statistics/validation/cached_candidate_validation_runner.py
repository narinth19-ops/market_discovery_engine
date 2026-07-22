from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.candidate_validator import (
    CandidateStatisticalValidator,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


class CachedCandidateValidationRunner:
    """
    Validate candidates using precomputed
    walk-forward outcome cache.

    This avoids rerunning walk-forward
    transformation for every candidate.
    """

    def __init__(
        self,
        validator: CandidateStatisticalValidator | None = None,
    ) -> None:
        self._validator = (
            validator
            or CandidateStatisticalValidator()
        )

    def validate(
        self,
        candidate: str,
        outcome_cache: pd.DataFrame,
        *,
        min_samples: int = 1,
    ) -> StatisticalValidationResult | None:
        outcomes = (
            outcome_cache.loc[
                outcome_cache["candidate"]
                == candidate,
                "outcome_value",
            ]
        )

        if outcomes.empty:
            return None

        try:
            return self._validator.validate(
                candidate=candidate,
                outcomes=outcomes,
                min_samples=min_samples,
            )
        except ValueError:
            return None
