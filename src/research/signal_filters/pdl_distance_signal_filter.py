from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class PDLDistanceSignalFilter(SignalFilter):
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
        if "pdl_distance_bucket" not in row:
            raise ValueError(
                "Missing required field: pdl_distance_bucket"
            )

        return bool(
            row["pdl_distance_bucket"]
            == self.expected_bucket
        )
