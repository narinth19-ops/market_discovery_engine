from __future__ import annotations

import ast
from collections.abc import Callable, Iterable

import pandas as pd

from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


class WalkForwardExpansionAdapter:
    def run(
        self,
        candidates: pd.DataFrame,
        observations_by_year: (
            dict[int, pd.DataFrame]
            | Iterable[tuple[int, pd.DataFrame]]
            | Callable[
                [],
                Iterable[tuple[int, pd.DataFrame]],
            ]
        ),
    ) -> pd.DataFrame:
        results: list[pd.DataFrame] = []

        for _, candidate_row in candidates.iterrows():
            candidate_name = candidate_row["candidate"]
            expanded_filter = candidate_row["expanded_filter"]

            if isinstance(expanded_filter, str):
                expanded_filter = ast.literal_eval(
                    expanded_filter
                )

            walk_forward = IncrementalWalkForward()

            if isinstance(observations_by_year, dict):
                yearly_observations = sorted(
                    observations_by_year.items()
                )
            elif callable(observations_by_year):
                yearly_observations = (
                    observations_by_year()
                )
            else:
                yearly_observations = (
                    observations_by_year
                )

            for year, observations in yearly_observations:
                walk_forward.process_year(
                    year=year,
                    observations=observations,
                    candidate_filter=expanded_filter,
                )

            candidate_result = (
                walk_forward.finalize().copy()
            )

            if candidate_result.empty:
                continue

            candidate_result = candidate_result[
                candidate_result["count"] > 0
            ].copy()

            if candidate_result.empty:
                continue

            candidate_result.insert(
                0,
                "candidate",
                candidate_name,
            )

            results.append(candidate_result)

        if not results:
            return pd.DataFrame()

        return pd.concat(
            results,
            ignore_index=True,
        )
