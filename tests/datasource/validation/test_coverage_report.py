from datetime import datetime, timezone

from src.datasource.validation.coverage import (
    DatasetCoverageReport,
)


def test_coverage_report_contains_dataset_metrics():

    report = DatasetCoverageReport(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        row_count=100,
        start_time=datetime(
            2026,
            1,
            1,
            tzinfo=timezone.utc,
        ),
        end_time=datetime(
            2026,
            1,
            5,
            tzinfo=timezone.utc,
        ),
        coverage_ratio=1.0,
    )

    assert report.symbol == "XAUUSD"
    assert report.row_count == 100
    assert report.coverage_ratio == 1.0
