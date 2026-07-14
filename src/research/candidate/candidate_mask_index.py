from __future__ import annotations

import pandas as pd


class CandidateMaskIndex:
    def __init__(
        self,
        observations: pd.DataFrame,
    ) -> None:
        self._column_names = frozenset(
            observations.columns
        )
        self._masks: dict[
            tuple[str, object],
            pd.Series,
        ] = {}

    def get(
        self,
        observations: pd.DataFrame,
        column: str,
        value: object,
    ) -> pd.Series:
        if column not in self._column_names:
            raise KeyError(column)

        if column not in observations.columns:
            raise KeyError(column)

        key = (column, value)

        cached = self._masks.get(key)

        if cached is not None:
            return cached

        mask = observations[column].eq(value)

        self._masks[key] = mask

        return mask
