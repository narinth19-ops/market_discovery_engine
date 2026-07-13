from __future__ import annotations

from typing import Mapping, Any

import numpy as np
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

        mask = np.ones(
            len(data),
            dtype=bool,
        )

        for column, value in filters.items():
            if column not in data.columns:
                raise KeyError(
                    f"Missing required filter column: {column}"
                )

            mask &= (
                data[column].to_numpy()
                == value
            )

        return data.iloc[mask].copy()
