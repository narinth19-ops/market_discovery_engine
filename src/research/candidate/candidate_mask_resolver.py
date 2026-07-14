from __future__ import annotations

from typing import Any

import pandas as pd

from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)


class CandidateMaskResolver:
    """
    Resolve a boolean mask for candidate filters.

    Optimization strategy selection is kept outside CandidateFilter.
    """

    def resolve(
        self,
        *,
        observations: pd.DataFrame,
        filters: tuple[tuple[str, Any], ...],
        mask_index: CandidateMaskIndex | None = None,
        prefix_mask_state=None,
    ) -> pd.Series:
        if mask_index is not None and prefix_mask_state is not None:
            return prefix_mask_state.get(
                observations=observations,
                filters=filters,
                atomic_mask_index=mask_index,
            )

        if mask_index is not None:
            filter_items = iter(filters)

            first_column, first_value = next(
                filter_items
            )

            mask = mask_index.get(
                observations=observations,
                column=first_column,
                value=first_value,
            ).copy()

            for column, value in filter_items:
                mask &= mask_index.get(
                    observations=observations,
                    column=column,
                    value=value,
                )

            return mask

        filter_items = iter(filters)

        first_column, first_value = next(
            filter_items
        )

        if first_column not in observations.columns:
            raise KeyError(
                f"Missing required filter column: {first_column}"
            )

        mask = observations[first_column] == first_value
        mask.name = None

        for column, value in filter_items:
            if column not in observations.columns:
                raise KeyError(
                    f"Missing required filter column: {column}"
                )

            mask &= observations[column] == value

        return mask
