import pandas as pd
import pytest

from src.features.hour_of_day import compute_hour_of_day


def test_compute_hour_of_day_extracts_hour_from_timestamps() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 00:15:00",
                "2026-01-01 08:30:00",
                "2026-01-01 13:45:00",
                "2026-01-01 23:59:00",
            ]
        ),
        index=[10, 20, 30, 40],
    )

    result = compute_hour_of_day(timestamps)

    expected = pd.Series(
        [0, 8, 13, 23],
        index=timestamps.index,
        name="hour_of_day",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_hour_of_day_preserves_timezone_local_hour() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 09:00:00+07:00",
                "2026-01-01 22:00:00+07:00",
            ]
        )
    )

    result = compute_hour_of_day(timestamps)

    expected = pd.Series(
        [9, 22],
        name="hour_of_day",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_hour_of_day_preserves_missing_values() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 05:00:00",
                None,
                "2026-01-01 17:00:00",
            ]
        )
    )

    result = compute_hour_of_day(timestamps)

    expected = pd.Series(
        [5, pd.NA, 17],
        name="hour_of_day",
        dtype="Int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_hour_of_day_supports_empty_series() -> None:
    timestamps = pd.Series([], dtype="datetime64[ns]")

    result = compute_hour_of_day(timestamps)

    expected = pd.Series(
        [],
        name="hour_of_day",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_hour_of_day_rejects_non_datetime_series() -> None:
    timestamps = pd.Series(
        ["2026-01-01 09:00:00"],
        dtype="object",
    )

    with pytest.raises(
        TypeError,
        match="timestamps must have a datetime dtype",
    ):
        compute_hour_of_day(timestamps)
