from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.weekday_signal_filter import (
    WeekdaySignalFilter,
)


def test_matches_when_weekday_equals_expected_value() -> None:
    signal_filter = WeekdaySignalFilter(
        expected_weekday="Monday",
    )

    row = pd.Series(
        {
            "weekday": "Monday",
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_weekday_differs() -> None:
    signal_filter = WeekdaySignalFilter(
        expected_weekday="Monday",
    )

    row = pd.Series(
        {
            "weekday": "Friday",
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_value_error_when_weekday_column_is_missing() -> None:
    signal_filter = WeekdaySignalFilter(
        expected_weekday="Monday",
    )

    row = pd.Series(
        {
            "session": "London",
        }
    )

    with pytest.raises(
        ValueError,
        match="weekday",
    ):
        signal_filter.matches(row)


def test_raises_value_error_when_expected_weekday_is_empty() -> None:
    with pytest.raises(
        ValueError,
        match="expected_weekday",
    ):
        WeekdaySignalFilter(
            expected_weekday="",
        )
