from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import (
    Candidate,
)
from src.research.candidate.parser import (
    CandidateParser,
)
from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.statistics.validation.candidate_validation_runner import (
    CandidateValidationRunner,
)


class StatisticalValidationPipelineRunner:
    """
    Orchestrates batch candidate statistical validation.

    This layer connects:
    ranking dataframe ->
    candidate parsing ->
    candidate validation runner.
    """

    def __init__(
        self,
        parser: CandidateParser | None = None,
        validation_runner: CandidateValidationRunner | None = None,
    ) -> None:
        self._parser = (
            parser
            or CandidateParser()
        )

        self._validation_runner = (
            validation_runner
            or CandidateValidationRunner()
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

        results: list[dict[str, object]] = []

        for candidate_name in ranking_results[
            "candidate"
        ]:
            candidate = Candidate(
                name=candidate_name,
                filters=self._parser.parse(
                    candidate_name
                ),
            )

            validation = (
                self._validation_runner.validate(
                    candidate,
                    repository,
                )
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
