from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class WeekdaySignalFilter(SignalFilter):
    def __init__(
        self,
        expected_weekday: str,
    ) -> None:
        if not expected_weekday:
            raise ValueError(
                "expected_weekday must not be empty"
            )

        self.expected_weekday = expected_weekday

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        if "weekday" not in row:
            raise ValueError(
                "Missing required field: weekday"
            )

        return bool(
            row["weekday"] == self.expected_weekday
        )
