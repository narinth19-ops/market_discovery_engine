import pandas as pd
import pytest

from src.features.hour_bucket import compute_hour_bucket


def test_compute_hour_bucket_groups_hours_into_four_hour_intervals() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 00:00:00",
                "2026-01-01 03:59:00",
                "2026-01-01 04:00:00",
                "2026-01-01 07:59:00",
                "2026-01-01 08:00:00",
                "2026-01-01 11:59:00",
                "2026-01-01 12:00:00",
                "2026-01-01 15:59:00",
                "2026-01-01 16:00:00",
                "2026-01-01 19:59:00",
                "2026-01-01 20:00:00",
                "2026-01-01 23:59:00",
            ]
        ),
        index=range(100, 112),
    )

    result = compute_hour_bucket(timestamps)

    expected = pd.Series(
        [
            0,
            0,
            1,
            1,
            2,
            2,
            3,
            3,
            4,
            4,
            5,
            5,
        ],
        index=timestamps.index,
        name="hour_bucket",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_hour_bucket_preserves_timezone_local_hour() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 03:00:00+07:00",
                "2026-01-01 14:00:00+07:00",
                "2026-01-01 22:00:00+07:00",
            ]
        )
    )

    result = compute_hour_bucket(timestamps)

    expected = pd.Series(
        [0, 3, 5],
        name="hour_bucket",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_hour_bucket_preserves_missing_values() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 05:00:00",
                None,
                "2026-01-01 21:00:00",
            ]
        )
    )

    result = compute_hour_bucket(timestamps)

    expected = pd.Series(
        [1, pd.NA, 5],
        name="hour_bucket",
        dtype="Int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_hour_bucket_supports_empty_series() -> None:
    timestamps = pd.Series([], dtype="datetime64[ns]")

    result = compute_hour_bucket(timestamps)

    expected = pd.Series(
        [],
        name="hour_bucket",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_hour_bucket_rejects_non_datetime_series() -> None:
    timestamps = pd.Series(
        ["2026-01-01 09:00:00"],
        dtype="object",
    )

    with pytest.raises(
        TypeError,
        match="timestamps must have a datetime dtype",
    ):
        compute_hour_bucket(timestamps)
