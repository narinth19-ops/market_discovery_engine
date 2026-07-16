import pandas as pd
import pytest

from src.features.week_of_month import compute_week_of_month


def test_compute_week_of_month_groups_days_into_seven_day_intervals() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 00:00:00",
                "2026-01-07 23:59:00",
                "2026-01-08 00:00:00",
                "2026-01-14 23:59:00",
                "2026-01-15 00:00:00",
                "2026-01-21 23:59:00",
                "2026-01-22 00:00:00",
                "2026-01-28 23:59:00",
                "2026-01-29 00:00:00",
                "2026-01-31 23:59:00",
            ]
        ),
        index=range(100, 110),
    )

    result = compute_week_of_month(timestamps)

    expected = pd.Series(
        [1, 1, 2, 2, 3, 3, 4, 4, 5, 5],
        index=timestamps.index,
        name="week_of_month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_week_of_month_preserves_timezone_local_day() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-07 23:30:00+07:00",
                "2026-01-08 00:30:00+07:00",
                "2026-01-29 12:00:00+07:00",
            ]
        )
    )

    result = compute_week_of_month(timestamps)

    expected = pd.Series(
        [1, 2, 5],
        name="week_of_month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_week_of_month_preserves_missing_values() -> None:
    timestamps = pd.Series(
        pd.to_datetime(
            [
                "2026-01-05 09:00:00",
                None,
                "2026-01-30 18:00:00",
            ]
        )
    )

    result = compute_week_of_month(timestamps)

    expected = pd.Series(
        [1, pd.NA, 5],
        name="week_of_month",
        dtype="Int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_week_of_month_supports_empty_series() -> None:
    timestamps = pd.Series([], dtype="datetime64[ns]")

    result = compute_week_of_month(timestamps)

    expected = pd.Series(
        [],
        name="week_of_month",
        dtype="int64",
    )

    pd.testing.assert_series_equal(result, expected)


def test_compute_week_of_month_rejects_non_datetime_series() -> None:
    timestamps = pd.Series(
        ["2026-01-01 09:00:00"],
        dtype="object",
    )

    with pytest.raises(
        TypeError,
        match="timestamps must have a datetime dtype",
    ):
        compute_week_of_month(timestamps)
