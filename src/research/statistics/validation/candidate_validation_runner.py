from __future__ import annotations

from src.research.candidate.generator import (
    Candidate,
)
from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.statistics.validation.walk_forward_candidate_outcome_extractor import (
    WalkForwardCandidateOutcomeExtractor,
)
from src.research.statistics.validation.candidate_validator import (
    CandidateStatisticalValidator,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


class CandidateValidationRunner:
    """
    Connect candidate outcome extraction with
    statistical validation.

    This class only orchestrates the workflow.
    It does not perform statistical calculations.
    """

    def __init__(
        self,
        extractor: WalkForwardCandidateOutcomeExtractor | None = None,
        validator: CandidateStatisticalValidator | None = None,
    ) -> None:
        self._extractor = (
            extractor
            or WalkForwardCandidateOutcomeExtractor()
        )

        self._validator = (
            validator
            or CandidateStatisticalValidator()
        )

    def validate(
        self,
        candidate: Candidate,
        repository: ObservationCacheRepository,
        *,
        min_samples: int = 1,
    ) -> StatisticalValidationResult:
        outcomes = self._extractor.extract(
            candidate,
            repository,
        )

        return self._validator.validate(
            candidate=candidate.name,
            outcomes=outcomes,
            min_samples=min_samples,
        )
