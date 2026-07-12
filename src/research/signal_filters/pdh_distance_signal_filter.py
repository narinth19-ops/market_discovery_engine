from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class PDHDistanceSignalFilter(SignalFilter):
    def __init__(
        self,
        expected_bucket: str,
    ) -> None:
        if not expected_bucket:
            raise ValueError(
                "expected_bucket must not be empty"
            )

        self.expected_bucket = expected_bucket

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        if "pdh_distance_bucket" not in row:
            raise ValueError(
                "Missing required field: pdh_distance_bucket"
            )

        return bool(
            row["pdh_distance_bucket"]
            == self.expected_bucket
        )
