import pandas as pd
import pytest

from src.features.month import compute_month


def test_compute_month_extracts_calendar_month() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-15 00:00:00",
                "2026-04-30 12:30:00",
                "2026-07-16 23:59:00",
                "2026-12-31 08:00:00",
            ]
        ),
        index=[10, 20, 30, 40],
    )

    result = compute_month(timestamps)

    expected = pd.Series(
        [1, 4, 7, 12],
        index=timestamps.index,
        name="month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_month_preserves_timezone_local_month() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-31 23:30:00+07:00",
                "2026-12-01 00:30:00+07:00",
            ]
        )
    )

    result = compute_month(timestamps)

    expected = pd.Series(
        [1, 12],
        name="month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_month_preserves_missing_values() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-02-05 09:00:00",
                None,
                "2026-11-27 18:00:00",
            ]
        )
    )

    result = compute_month(timestamps)

    expected = pd.Series(
        [2, pd.NA, 11],
        name="month",
        dtype="Int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_month_supports_empty_series() -> None:
    timestamps = pd.Series([], dtype="datetime64[ns]")

    result = compute_month(timestamps)

    expected = pd.Series(
        [],
        name="month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_month_rejects_non_datetime_series() -> None:
    timestamps = pd.Series(
        ["2026-01-01 09:00:00"],
        dtype="object",
    )

    with pytest.raises(
        TypeError,
        match="timestamps must have a datetime dtype",
    ):
        compute_month(timestamps)
