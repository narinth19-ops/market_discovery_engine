from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.breakout_strength_signal_filter import (
    BreakoutStrengthSignalFilter,
)


def test_matches_when_breakout_strength_equals_expected_value() -> None:
    signal_filter = BreakoutStrengthSignalFilter(
        expected_bucket="q4",
    )

    row = pd.Series(
        {
            "breakout_strength_bucket": "q4",
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_breakout_strength_differs() -> None:
    signal_filter = BreakoutStrengthSignalFilter(
        expected_bucket="q4",
    )

    row = pd.Series(
        {
            "breakout_strength_bucket": "q1",
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_when_breakout_strength_column_missing() -> None:
    signal_filter = BreakoutStrengthSignalFilter(
        expected_bucket="q4",
    )

    row = pd.Series(
        {
            "session": "London",
        }
    )

    with pytest.raises(
        ValueError,
        match="breakout_strength_bucket",
    ):
        signal_filter.matches(row)


def test_raises_when_expected_bucket_is_empty() -> None:
    with pytest.raises(
        ValueError,
        match="expected_bucket",
    ):
        BreakoutStrengthSignalFilter(
            expected_bucket="",
        )
