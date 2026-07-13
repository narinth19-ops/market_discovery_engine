from __future__ import annotations

from typing import Mapping, Any

import pandas as pd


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
    ) -> pd.DataFrame:
        if data.empty:
            return data.copy()

        if not filters:
            return data.copy()

        filter_items = iter(filters.items())

        first_column, first_value = next(
            filter_items
        )

        if first_column not in data.columns:
            raise KeyError(
                f"Missing required filter column: {first_column}"
            )

        mask = (
            data[first_column]
            == first_value
        )

        for column, value in filter_items:
            if column not in data.columns:
                raise KeyError(
                    f"Missing required filter column: {column}"
                )

            mask &= data[column] == value

        return data.loc[mask].copy()
