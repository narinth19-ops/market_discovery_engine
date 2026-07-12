from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.pdl_distance_signal_filter import (
    PDLDistanceSignalFilter,
)


def test_matches_when_pdl_distance_equals_expected_value() -> None:
    signal_filter = PDLDistanceSignalFilter(
        expected_bucket="near",
    )

    row = pd.Series(
        {
            "pdl_distance_bucket": "near",
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_pdl_distance_differs() -> None:
    signal_filter = PDLDistanceSignalFilter(
        expected_bucket="near",
    )

    row = pd.Series(
        {
            "pdl_distance_bucket": "far",
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_when_pdl_distance_column_missing() -> None:
    signal_filter = PDLDistanceSignalFilter(
        expected_bucket="near",
    )

    row = pd.Series(
        {
            "session": "London",
        }
    )

    with pytest.raises(
        ValueError,
        match="pdl_distance_bucket",
    ):
        signal_filter.matches(row)


def test_raises_when_expected_bucket_is_empty() -> None:
    with pytest.raises(
        ValueError,
        match="expected_bucket",
    ):
        PDLDistanceSignalFilter(
            expected_bucket="",
        )
