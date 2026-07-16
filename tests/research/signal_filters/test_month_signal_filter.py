from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.month_signal_filter import (
    MonthSignalFilter,
)


def test_matches_when_month_equals_expected_value() -> None:
    signal_filter = MonthSignalFilter(
        expected_month=7,
    )

    row = pd.Series(
        {
            "month": 7,
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_month_differs() -> None:
    signal_filter = MonthSignalFilter(
        expected_month=7,
    )

    row = pd.Series(
        {
            "month": 8,
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_when_month_column_is_missing() -> None:
    signal_filter = MonthSignalFilter(
        expected_month=7,
    )

    row = pd.Series(
        {
            "week_of_month": 3,
        }
    )

    with pytest.raises(
        ValueError,
        match="month",
    ):
        signal_filter.matches(row)


@pytest.mark.parametrize(
    "expected_month",
    [
        0,
        13,
    ],
)
def test_rejects_month_outside_calendar_range(
    expected_month: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="expected_month",
    ):
        MonthSignalFilter(
            expected_month=expected_month,
        )
