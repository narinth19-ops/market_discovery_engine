from datetime import datetime, timezone

from src.datasource.validation.calculator import (
    calculate_coverage_ratio,
)


def test_calculate_full_hourly_coverage():

    ratio = calculate_coverage_ratio(
        row_count=24,
        start_time=datetime(
            2026,
            1,
            1,
            tzinfo=timezone.utc,
        ),
        end_time=datetime(
            2026,
            1,
            2,
            tzinfo=timezone.utc,
        ),
        timeframe="1h",
    )

    assert ratio == 1.0


def test_calculate_partial_hourly_coverage():

    ratio = calculate_coverage_ratio(
        row_count=12,
        start_time=datetime(
            2026,
            1,
            1,
            tzinfo=timezone.utc,
        ),
        end_time=datetime(
            2026,
            1,
            2,
            tzinfo=timezone.utc,
        ),
        timeframe="1h",
    )

    assert ratio == 0.5
