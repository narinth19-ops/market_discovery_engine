from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.day_of_month_signal_filter import (
    DayOfMonthSignalFilter,
)


def test_matches_when_day_of_month_equals_expected_value() -> None:
    signal_filter = DayOfMonthSignalFilter(
        expected_day=15,
    )

    row = pd.Series(
        {
            "day_of_month": 15,
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_day_of_month_differs() -> None:
    signal_filter = DayOfMonthSignalFilter(
        expected_day=15,
    )

    row = pd.Series(
        {
            "day_of_month": 16,
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_when_day_of_month_column_is_missing() -> None:
    signal_filter = DayOfMonthSignalFilter(
        expected_day=15,
    )

    row = pd.Series(
        {
            "hour_of_day": 9,
        }
    )

    with pytest.raises(
        ValueError,
        match="day_of_month",
    ):
        signal_filter.matches(row)


@pytest.mark.parametrize(
    "expected_day",
    [
        0,
        32,
    ],
)
def test_rejects_day_outside_calendar_range(
    expected_day: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="expected_day",
    ):
        DayOfMonthSignalFilter(
            expected_day=expected_day,
        )
