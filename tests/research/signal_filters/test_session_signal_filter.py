from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.session_signal_filter import (
    SessionSignalFilter,
)


def test_matches_when_session_equals_expected_value() -> None:
    signal_filter = SessionSignalFilter(
        expected_session="London",
    )

    row = pd.Series(
        {
            "session": "London",
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_session_differs() -> None:
    signal_filter = SessionSignalFilter(
        expected_session="London",
    )

    row = pd.Series(
        {
            "session": "Asia",
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_value_error_when_session_column_is_missing() -> None:
    signal_filter = SessionSignalFilter(
        expected_session="London",
    )

    row = pd.Series(
        {
            "atr_regime": "high",
        }
    )

    with pytest.raises(
        ValueError,
        match="session",
    ):
        signal_filter.matches(row)


def test_raises_value_error_when_expected_session_is_empty() -> None:
    with pytest.raises(
        ValueError,
        match="expected_session",
    ):
        SessionSignalFilter(
            expected_session="",
        )
