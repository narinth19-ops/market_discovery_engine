from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import (
    Candidate,
)
from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


class WalkForwardOutcomeCacheBuilder:
    """
    Build candidate outcome cache using a shared
    walk-forward transformation pipeline.

    The walk-forward state is reused across years
    to preserve train/test behavior and avoid
    repeated transformation work.
    """

    def build(
        self,
        candidates: list[Candidate],
        repository,
    ) -> pd.DataFrame:
        rows: list[dict[str, object]] = []

        walk_forward = IncrementalWalkForward()

        is_first_year = True

        for year, observations in repository.iter_years():
            transformed = walk_forward.transform_and_update_year(
                year=year,
                observations=observations,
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
                    rows.append(
                        {
                            "candidate": candidate.name,
                            "test_year": year,
                            "outcome_value": outcome,
                        }
                    )

        return pd.DataFrame(
            rows,
            columns=[
                "candidate",
                "test_year",
                "outcome_value",
            ],
        )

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
