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
from src.research.statistics.validation.walk_forward_outcome_cache import (
    WalkForwardOutcomeCacheBuilder,
)
from src.research.statistics.validation.cached_candidate_validation_runner import (
    CachedCandidateValidationRunner,
)

from src.research.statistics.validation.streaming_candidate_validation_runner import (
    StreamingCandidateValidationRunner,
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
        outcome_cache_builder: WalkForwardOutcomeCacheBuilder | None = None,
        cached_validation_runner: CachedCandidateValidationRunner | None = None,
        streaming_validation_runner: StreamingCandidateValidationRunner | None = None,
    ) -> None:
        self._parser = (
            parser
            or CandidateParser()
        )

        self._validation_runner = (
            validation_runner
            or CandidateValidationRunner()
        )

        self._outcome_cache_builder = (
            outcome_cache_builder
        )

        self._cached_validation_runner = (
            cached_validation_runner
        )

        self._streaming_validation_runner = (
            streaming_validation_runner
        )

    def _run_cached_validation(
        self,
        ranking_results: pd.DataFrame,
        repository: ObservationCacheRepository,
    ) -> pd.DataFrame:
        if (
            self._outcome_cache_builder is None
            or self._cached_validation_runner is None
        ):
            raise RuntimeError(
                "Cached validation dependencies are required"
            )

        candidates = [
            Candidate(
                name=name,
                filters=self._parser.parse(name),
            )
            for name in ranking_results[
                "candidate"
            ]
        ]

        outcome_cache = (
            self._outcome_cache_builder.build(
                candidates,
                repository,
            )
        )

        results: list[dict[str, object]] = []

        for candidate in candidates:
            validation = (
                self._cached_validation_runner.validate(
                    candidate.name,
                    outcome_cache,
                )
            )

            if validation is None:
                continue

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

        return pd.DataFrame(
            results,
            columns=[
                "candidate",
                "sample_size",
                "mean_return",
                "effect_size",
                "statistical_power",
                "p_value",
            ],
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

        if (
            self._outcome_cache_builder is not None
            and self._cached_validation_runner is not None
        ):
            return self._run_cached_validation(
                ranking_results,
                repository,
            )

        if self._streaming_validation_runner is not None:
            return self._streaming_validation_runner.validate(
                [
                    Candidate(
                        name=name,
                        filters=self._parser.parse(name),
                    )
                    for name in ranking_results[
                        "candidate"
                    ]
                ],
                repository,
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
