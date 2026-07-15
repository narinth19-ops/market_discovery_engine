from datetime import datetime, timezone

from src.datasource.validation.coverage import (
    DatasetCoverageReport,
)


def test_report_supports_missing_intervals():

    report = DatasetCoverageReport(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        row_count=10,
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
        coverage_ratio=0.9,
        missing_intervals=[
            datetime(
                2026,
                1,
                1,
                5,
                tzinfo=timezone.utc,
            )
        ],
    )

    assert len(
        report.missing_intervals
    ) == 1
