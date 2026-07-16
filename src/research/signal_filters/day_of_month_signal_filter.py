from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class DayOfMonthSignalFilter(SignalFilter):
    def __init__(
        self,
        expected_day: int,
    ) -> None:
        if not 1 <= expected_day <= 31:
            raise ValueError(
                "expected_day must be between 1 and 31"
            )

        self.expected_day = expected_day

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        column = "day_of_month"

        if column not in row:
            raise ValueError(
                f"Missing required field: {column}"
            )

        return bool(
            row[column] == self.expected_day
        )
