from __future__ import annotations

import pandas as pd

from src.research.candidate.parser import (
    CandidateParser,
)
from src.research.candidate.generator import (
    Candidate,
)
from src.research.statistics.validation.candidate_outcome_extractor import (
    CandidateOutcomeExtractor,
)
from src.research.statistics.validation.candidate_validator import (
    CandidateStatisticalValidator,
)
from src.research.observations.repository import (
    ObservationCacheRepository,
)


class StatisticalValidationPipelineRunner:
    """
    Orchestrates candidate statistical validation.

    This layer only connects:
    candidate parsing ->
    outcome extraction ->
    statistical validation.
    """

    def __init__(
        self,
        extractor: CandidateOutcomeExtractor | None = None,
        validator: CandidateStatisticalValidator | None = None,
    ) -> None:
        self._extractor = (
            extractor
            or CandidateOutcomeExtractor()
        )

        self._validator = (
            validator
            or CandidateStatisticalValidator()
        )

    def run(
        self,
        ranking_results: pd.DataFrame,
        repository: ObservationCacheRepository,
    ) -> pd.DataFrame:
        if "candidate" not in ranking_results.columns:
            raise ValueError(
                "Missing required column: candidate"
            )

        results = []

        for candidate_name in ranking_results[
            "candidate"
        ]:
            candidate = Candidate(
                name=candidate_name,
                filters=CandidateParser().parse(
                    candidate_name
                ),
            )

            outcomes = self._extractor.extract(
                candidate,
                repository,
            )

            validation = self._validator.validate(
                candidate=candidate.name,
                outcomes=outcomes,
            )

            results.append(
                {
                    "candidate": validation.candidate,
                    "sample_size": validation.sample_size,
                    "mean_return": validation.mean_return,
                    "effect_size": validation.effect_size,
                    "statistical_power": validation.statistical_power,
                    "p_value": validation.p_value,
                }
            )

        return pd.DataFrame(results)
