from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class MonthSignalFilter(SignalFilter):
    def __init__(
        self,
        expected_month: int,
    ) -> None:
        if not 1 <= expected_month <= 12:
            raise ValueError(
                "expected_month must be between 1 and 12"
            )

        self.expected_month = expected_month

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        column = "month"

        if column not in row:
            raise ValueError(
                f"Missing required field: {column}"
            )

        return bool(
            row[column] == self.expected_month
        )
