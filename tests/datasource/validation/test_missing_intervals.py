from datetime import datetime, timezone

from src.datasource.validation.gaps import (
    find_missing_intervals,
)


def test_detects_missing_hour():

    timestamps = [
        datetime(
            2026,
            1,
            1,
            0,
            tzinfo=timezone.utc,
        ),
        datetime(
            2026,
            1,
            1,
            2,
            tzinfo=timezone.utc,
        ),
    ]

    gaps = find_missing_intervals(
        timestamps,
        timeframe="1h",
    )

    assert gaps == [
        datetime(
            2026,
            1,
            1,
            1,
            tzinfo=timezone.utc,
        )
    ]
