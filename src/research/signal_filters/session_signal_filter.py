from __future__ import annotations

import pandas as pd

from src.research.signal_filters.base import SignalFilter


class SessionSignalFilter(SignalFilter):
    def __init__(
        self,
        expected_session: str,
    ) -> None:
        if not expected_session:
            raise ValueError(
                "expected_session must not be empty"
            )

        self.expected_session = expected_session

    def matches(
        self,
        row: pd.Series,
    ) -> bool:
        if "session" not in row:
            raise ValueError(
                "Missing required field: session"
            )

        return bool(
            row["session"] == self.expected_session
        )
