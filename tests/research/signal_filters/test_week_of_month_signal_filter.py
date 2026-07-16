from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.week_of_month_signal_filter import (
    WeekOfMonthSignalFilter,
)


def test_matches_when_week_of_month_equals_expected_value() -> None:
    signal_filter = WeekOfMonthSignalFilter(
        expected_week=3,
    )

    row = pd.Series(
        {
            "week_of_month": 3,
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_week_of_month_differs() -> None:
    signal_filter = WeekOfMonthSignalFilter(
        expected_week=3,
    )

    row = pd.Series(
        {
            "week_of_month": 4,
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_when_week_of_month_column_is_missing() -> None:
    signal_filter = WeekOfMonthSignalFilter(
        expected_week=3,
    )

    row = pd.Series(
        {
            "day_of_month": 15,
        }
    )

    with pytest.raises(
        ValueError,
        match="week_of_month",
    ):
        signal_filter.matches(row)


@pytest.mark.parametrize(
    "expected_week",
    [
        0,
        6,
    ],
)
def test_rejects_week_outside_calendar_range(
    expected_week: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="expected_week",
    ):
        WeekOfMonthSignalFilter(
            expected_week=expected_week,
        )
