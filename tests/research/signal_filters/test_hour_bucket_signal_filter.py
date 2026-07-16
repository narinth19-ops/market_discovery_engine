from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.hour_bucket_signal_filter import (
    HourBucketSignalFilter,
)


def test_matches_when_hour_bucket_equals_expected_value() -> None:
    signal_filter = HourBucketSignalFilter(
        expected_bucket=2,
    )

    row = pd.Series(
        {
            "hour_bucket": 2,
        }
    )

    assert signal_filter.matches(row) is True


def test_does_not_match_when_hour_bucket_differs() -> None:
    signal_filter = HourBucketSignalFilter(
        expected_bucket=2,
    )

    row = pd.Series(
        {
            "hour_bucket": 3,
        }
    )

    assert signal_filter.matches(row) is False


def test_raises_when_hour_bucket_column_is_missing() -> None:
    signal_filter = HourBucketSignalFilter(
        expected_bucket=2,
    )

    row = pd.Series(
        {
            "hour_of_day": 9,
        }
    )

    with pytest.raises(
        ValueError,
        match="hour_bucket",
    ):
        signal_filter.matches(row)


@pytest.mark.parametrize(
    "expected_bucket",
    [
        -1,
        6,
    ],
)
def test_rejects_hour_bucket_outside_range(
    expected_bucket: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="expected_bucket",
    ):
        HourBucketSignalFilter(
            expected_bucket=expected_bucket,
        )
