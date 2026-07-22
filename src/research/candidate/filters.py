from __future__ import annotations

from typing import Any, Mapping

import pandas as pd

from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)
from src.research.candidate.candidate_mask_resolver import (
    CandidateMaskResolver,
)


class CandidateFilter:
    """
    Apply candidate filters to a DataFrame.

    Candidate filters are column=value mappings, for example:
        {"session": "Asia", "weekday": "Monday"}
    """

    def __init__(
        self,
        resolver: CandidateMaskResolver | None = None,
    ) -> None:
        self._resolver = resolver or CandidateMaskResolver()

    def apply(
        self,
        data: pd.DataFrame,
        filters: Mapping[str, Any],
        *,
        mask_cache=None,
        mask_index: CandidateMaskIndex | None = None,
        prefix_mask_state=None,
    ) -> pd.DataFrame:
        if data.empty:
            return data.copy()

        if not filters:
            return data.copy()

        if mask_cache is not None and mask_index is None:
            return mask_cache.apply(
                dict(filters)
            )

        mask = self.resolve_mask(
            data=data,
            filters=filters,
            mask_index=mask_index,
            prefix_mask_state=prefix_mask_state,
        )

        return data.loc[mask].copy()

    def resolve_mask(
        self,
        data: pd.DataFrame,
        filters: Mapping[str, Any],
        *,
        mask_index: CandidateMaskIndex | None = None,
        prefix_mask_state=None,
    ) -> pd.Series:
        return self._resolver.resolve(
            observations=data,
            filters=tuple(filters.items()),
            mask_index=mask_index,
            prefix_mask_state=prefix_mask_state,
        )
