from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.pdh_distance_signal_filter import (
    PDHDistanceSignalFilter,
)


def test_matches_when_pdh_distance_equals_expected_value() -> None:
    signal_filter = PDHDistanceSignalFilter(
        expected_bucket="near",
    )

    row = pd.Series(
        {
            "pdh_distance_bucket": "near",
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_pdh_distance_differs() -> None:
    signal_filter = PDHDistanceSignalFilter(
        expected_bucket="near",
    )

    row = pd.Series(
        {
            "pdh_distance_bucket": "far",
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_when_pdh_distance_column_missing() -> None:
    signal_filter = PDHDistanceSignalFilter(
        expected_bucket="near",
    )

    row = pd.Series(
        {
            "session": "London",
        }
    )

    with pytest.raises(
        ValueError,
        match="pdh_distance_bucket",
    ):
        signal_filter.matches(row)


def test_raises_when_expected_bucket_is_empty() -> None:
    with pytest.raises(
        ValueError,
        match="expected_bucket",
    ):
        PDHDistanceSignalFilter(
            expected_bucket="",
        )
