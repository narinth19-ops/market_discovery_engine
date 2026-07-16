from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class HourOfDaySignalFilter(SignalFilter):
    def __init__(
        self,
        expected_hour: int,
    ) -> None:
        if not 0 <= expected_hour <= 23:
            raise ValueError(
                "expected_hour must be between 0 and 23"
            )

        self.expected_hour = expected_hour

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        column = "hour_of_day"

        if column not in row:
            raise ValueError(
                f"Missing required field: {column}"
            )

        return bool(
            row[column] == self.expected_hour
        )
