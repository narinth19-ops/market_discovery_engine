from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class HourBucketSignalFilter(SignalFilter):
    def __init__(
        self,
        expected_bucket: int,
    ) -> None:
        if not 0 <= expected_bucket <= 5:
            raise ValueError(
                "expected_bucket must be between 0 and 5"
            )

        self.expected_bucket = expected_bucket

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        column = "hour_bucket"

        if column not in row:
            raise ValueError(
                f"Missing required field: {column}"
            )

        return bool(
            row[column] == self.expected_bucket
        )
