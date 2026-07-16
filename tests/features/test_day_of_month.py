import pandas as pd
import pytest

from src.features.day_of_month import compute_day_of_month


def test_compute_day_of_month_extracts_calendar_day() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 00:00:00",
                "2026-01-15 12:30:00",
                "2026-02-28 23:59:00",
                "2026-12-31 08:00:00",
            ]
        ),
        index=[10, 20, 30, 40],
    )

    result = compute_day_of_month(timestamps)

    expected = pd.Series(
        [1, 15, 28, 31],
        index=timestamps.index,
        name="day_of_month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_day_of_month_preserves_timezone_local_day() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 00:30:00+07:00",
                "2026-01-31 23:30:00+07:00",
            ]
        )
    )

    result = compute_day_of_month(timestamps)

    expected = pd.Series(
        [1, 31],
        name="day_of_month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_day_of_month_preserves_missing_values() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-05 09:00:00",
                None,
                "2026-01-27 18:00:00",
            ]
        )
    )

    result = compute_day_of_month(timestamps)

    expected = pd.Series(
        [5, pd.NA, 27],
        name="day_of_month",
        dtype="Int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_day_of_month_supports_empty_series() -> None:
    timestamps = pd.Series([], dtype="datetime64[ns]")

    result = compute_day_of_month(timestamps)

    expected = pd.Series(
        [],
        name="day_of_month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_day_of_month_rejects_non_datetime_series() -> None:
    timestamps = pd.Series(
        ["2026-01-01 09:00:00"],
        dtype="object",
    )

    with pytest.raises(
        TypeError,
        match="timestamps must have a datetime dtype",
    ):
        compute_day_of_month(timestamps)
