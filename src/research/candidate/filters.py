from __future__ import annotations

from typing import Any, Mapping

import pandas as pd

from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)


class CandidateFilter:
    """
    Apply candidate filters to a DataFrame.

    Candidate filters are column=value mappings, for example:
        {"session": "Asia", "weekday": "Monday"}
    """

    def apply(
        self,
        data: pd.DataFrame,
        filters: Mapping[str, Any],
        *,
        mask_cache=None,
        mask_index: CandidateMaskIndex | None = None,
    ) -> pd.DataFrame:
        if data.empty:
            return data.copy()

        if not filters:
            return data.copy()

        if mask_index is not None:
            filter_items = iter(filters.items())

            first_column, first_value = next(
                filter_items
            )

            mask = mask_index.get(
                observations=data,
                column=first_column,
                value=first_value,
            ).copy()

            for column, value in filter_items:
                mask &= mask_index.get(
                    observations=data,
                    column=column,
                    value=value,
                )

            return data.loc[mask].copy()

        if mask_cache is not None:
            return mask_cache.apply(
                dict(filters)
            )

        filter_items = iter(filters.items())

        first_column, first_value = next(
            filter_items
        )

        if first_column not in data.columns:
            raise KeyError(
                f"Missing required filter column: {first_column}"
            )

        mask = data[first_column] == first_value

        for column, value in filter_items:
            if column not in data.columns:
                raise KeyError(
                    f"Missing required filter column: {column}"
                )

            mask &= data[column] == value

        return data.loc[mask].copy()
