from __future__ import annotations

from typing import Any, Mapping

import pandas as pd


class WalkForwardCandidateFilter:
    def apply(
        self,
        *,
        observations: pd.DataFrame,
        filters: Mapping[str, Any],
    ) -> pd.DataFrame:
        if not filters:
            return observations.copy()

        mask = pd.Series(
            True,
            index=observations.index,
        )

        for column, value in filters.items():
            normalized_value = self.normalize_value(
                column=column,
                value=value,
            )

            mask &= observations[column].eq(
                normalized_value
            )

        return observations.loc[mask].copy()

    def normalize_value(
        self,
        *,
        column: str,
        value: Any,
    ) -> Any:
        if column == "session" and isinstance(value, str):
            return {
                "Asia": "asia",
                "London": "london",
                "NewYork": "new_york",
            }.get(value, value)

        if column == "atr_regime" and isinstance(value, str):
            return {
                "low": "low_atr",
                "mid": "mid_atr",
                "high": "high_atr",
            }.get(value, value)

        return value
