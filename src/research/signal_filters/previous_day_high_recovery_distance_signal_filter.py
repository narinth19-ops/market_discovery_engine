from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class PreviousDayHighRecoveryDistanceSignalFilter(SignalFilter):
    def __init__(
        self,
        expected_value: object,
    ) -> None:
        self.expected_value = expected_value

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        column = "previous_day_high_recovery_distance"

        if column not in row:
            raise ValueError(
                f"Missing required field: {column}"
            )

        return bool(
            row[column] == self.expected_value
        )
