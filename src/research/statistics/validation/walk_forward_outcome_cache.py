from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import (
    Candidate,
)
from src.research.candidate.walk_forward_candidate_filter import (
    WalkForwardCandidateFilter,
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
        candidate_filter = WalkForwardCandidateFilter()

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
                filtered = candidate_filter.apply(
                    observations=transformed,
                    filters=candidate.filters,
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
