from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.hour_of_day_signal_filter import (
    HourOfDaySignalFilter,
)


def test_matches_when_hour_of_day_equals_expected_value() -> None:
    signal_filter = HourOfDaySignalFilter(
        expected_hour=9,
    )

    row = pd.Series(
        {
            "hour_of_day": 9,
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_hour_of_day_differs() -> None:
    signal_filter = HourOfDaySignalFilter(
        expected_hour=9,
    )

    row = pd.Series(
        {
            "hour_of_day": 10,
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_when_hour_of_day_column_is_missing() -> None:
    signal_filter = HourOfDaySignalFilter(
        expected_hour=9,
    )

    row = pd.Series(
        {
            "session": "London",
        }
    )

    with pytest.raises(
        ValueError,
        match="hour_of_day",
    ):
        signal_filter.matches(row)


@pytest.mark.parametrize(
    "expected_hour",
    [
        -1,
        24,
    ],
)
def test_rejects_hour_outside_calendar_range(
    expected_hour: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="expected_hour",
    ):
        HourOfDaySignalFilter(
            expected_hour=expected_hour,
        )
