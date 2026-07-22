from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)
from src.research.candidate.walk_forward_candidate_filter import (
    WalkForwardCandidateFilter,
)
from src.research.statistics.validation.streaming_statistics import (
    StreamingStatistics,
)

from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


class StreamingCandidateValidationRunner:
    """
    Validate candidates using streaming statistics.

    This avoids materializing candidate outcome rows.
    """

    def validate(
        self,
        candidates,
        repository,
    ) -> pd.DataFrame:
        accumulators = {
            candidate.name: StreamingStatistics()
            for candidate in candidates
        }

        walk_forward = IncrementalWalkForward()
        candidate_filter = WalkForwardCandidateFilter()

        is_first_year = True

        for year, observations in repository.iter_years():

            transformed = (
                walk_forward
                .transform_and_update_year(
                    year=year,
                    observations=observations,
                )
            )

            if is_first_year:
                is_first_year = False
                continue

            for candidate in candidates:
                filtered = candidate_filter.apply(
                    observations=transformed,
                    filters=candidate.filters,
                )

                for outcome in filtered[
                    "outcome_value"
                ]:
                    accumulators[
                        candidate.name
                    ].add(
                        outcome
                    )

        rows = []

        for candidate in candidates:
            statistics = accumulators[
                candidate.name
            ]

            if statistics.count < 2:
                continue

            try:
                row = {
                    "candidate": candidate.name,
                    "sample_size": statistics.count,
                    "mean_return": statistics.mean(),
                    "effect_size": statistics.effect_size(),
                    "statistical_power": statistics.statistical_power(),
                    "p_value": statistics.p_value(),
                }
            except ValueError:
                continue

            rows.append(
                row
            )

        return pd.DataFrame(rows)
