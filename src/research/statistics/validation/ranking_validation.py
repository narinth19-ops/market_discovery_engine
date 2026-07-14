from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.candidate_validator import (
    CandidateStatisticalValidator,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


class RankingValidationAdapter:
    def validate_candidate(
        self,
        candidate: str,
        outcomes: pd.Series,
    ) -> StatisticalValidationResult:
        validator = CandidateStatisticalValidator()

        return validator.validate(
            candidate=candidate,
            outcomes=outcomes,
        )
