from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.result import (
    StatisticalValidationResult,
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
                filtered = self._apply_filter(
                    transformed,
                    candidate.filters,
                    walk_forward,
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

            if statistics.count == 0:
                continue

            rows.append(
                {
                    "candidate": candidate.name,
                    "sample_size": statistics.count,
                    "mean_return": statistics.mean(),
                    "effect_size": statistics.effect_size(),
                    "statistical_power": statistics.statistical_power(),
                    "p_value": statistics.p_value(),
                }
            )

        return pd.DataFrame(rows)

    def _apply_filter(
        self,
        observations: pd.DataFrame,
        filters: dict[str, object],
        walk_forward: IncrementalWalkForward,
    ) -> pd.DataFrame:
        if not filters:
            return observations

        mask = pd.Series(
            True,
            index=observations.index,
        )

        for column, value in filters.items():
            normalized_value = (
                walk_forward._normalize_filter_value(
                    column,
                    value,
                )
            )

            mask &= observations[column].eq(
                normalized_value
            )

        return observations.loc[mask]
