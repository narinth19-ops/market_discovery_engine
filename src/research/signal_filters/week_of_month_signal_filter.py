from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class WeekOfMonthSignalFilter(SignalFilter):
    def __init__(
        self,
        expected_week: int,
    ) -> None:
        if not 1 <= expected_week <= 5:
            raise ValueError(
                "expected_week must be between 1 and 5"
            )

        self.expected_week = expected_week

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        column = "week_of_month"

        if column not in row:
            raise ValueError(
                f"Missing required field: {column}"
            )

        return bool(
            row[column] == self.expected_week
        )
