from __future__ import annotations

from contextlib import nullcontext
from typing import Any

import pandas as pd

from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)
from src.research.candidate.candidate_mask_profiler import (
    CandidateMaskProfiler,
)


class CandidateMaskResolver:
    """
    Resolve a boolean mask for candidate filters.

    Optimization strategy selection is kept outside CandidateFilter.
    """

    def __init__(
        self,
        profiler: CandidateMaskProfiler | None = None,
    ) -> None:
        self._profiler = profiler

    def _measure(
        self,
        label: str,
    ):
        if self._profiler is None:
            return nullcontext()

        return self._profiler.measure(label)

    def resolve(
        self,
        *,
        observations: pd.DataFrame,
        filters: tuple[tuple[str, Any], ...],
        mask_index: CandidateMaskIndex | None = None,
        prefix_mask_state=None,
    ) -> pd.Series:
        if mask_index is not None and prefix_mask_state is not None:
            with self._measure("prefix_resolution"):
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

            with self._measure("atomic_index_lookup"):
                mask = mask_index.get(
                    observations=observations,
                    column=first_column,
                    value=first_value,
                ).copy()

            for column, value in filter_items:
                if not mask.any():
                    return mask

                with self._measure("atomic_index_lookup"):
                    atomic_mask = mask_index.get(
                        observations=observations,
                        column=column,
                        value=value,
                    )

                with self._measure("mask_combination"):
                    mask &= atomic_mask

            return mask

        filter_items = iter(filters)

        first_column, first_value = next(
            filter_items
        )

        if first_column not in observations.columns:
            raise KeyError(
                f"Missing required filter column: {first_column}"
            )

        with self._measure("direct_comparison"):
            mask = observations[first_column] == first_value

        mask.name = None

        for column, value in filter_items:
            if column not in observations.columns:
                raise KeyError(
                    f"Missing required filter column: {column}"
                )

            with self._measure("direct_comparison"):
                comparison = observations[column] == value

            with self._measure("mask_combination"):
                mask &= comparison

        return mask
