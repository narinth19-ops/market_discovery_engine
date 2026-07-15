from datetime import datetime, timedelta

from src.datasource.validation.coverage import (
    DatasetCoverageReport,
)
from src.datasource.validation.gap_classifier import (
    GapCategory,
    GapClassification,
)


def test_report_counts_expected_missing_intervals() -> None:
    weekend_start = datetime(2026, 1, 3, 13)
    weekend_end = datetime(2026, 1, 4, 12)
    saturday_gap = datetime(2026, 4, 4, 15)

    missing_intervals = [
        weekend_start + timedelta(hours=offset)
        for offset in range(24)
    ]
    missing_intervals.append(saturday_gap)

    report = DatasetCoverageReport(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        row_count=4668,
        start_time=datetime(2026, 1, 1),
        end_time=datetime(2026, 7, 15),
        coverage_ratio=0.9965841161400513,
        missing_intervals=missing_intervals,
        gap_classifications=[
            GapClassification(
                start=weekend_start,
                end=weekend_end,
                category=GapCategory.WEEKEND,
                expected=True,
            ),
            GapClassification(
                start=saturday_gap,
                end=saturday_gap,
                category=GapCategory.MARKET_CLOSE,
                expected=True,
            ),
        ],
    )

    assert report.total_missing_intervals == 25
    assert report.expected_market_gaps == 25
    assert report.unexpected_gaps == 0


def test_report_counts_unexpected_missing_intervals() -> None:
    weekend_gap = datetime(2026, 4, 4, 15)
    weekday_start = datetime(2026, 4, 7, 10)
    weekday_end = datetime(2026, 4, 7, 12)

    report = DatasetCoverageReport(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        row_count=100,
        start_time=datetime(2026, 4, 1),
        end_time=datetime(2026, 4, 10),
        coverage_ratio=0.98,
        missing_intervals=[
            weekend_gap,
            weekday_start,
            datetime(2026, 4, 7, 11),
            weekday_end,
        ],
        gap_classifications=[
            GapClassification(
                start=weekend_gap,
                end=weekend_gap,
                category=GapCategory.MARKET_CLOSE,
                expected=True,
            ),
            GapClassification(
                start=weekday_start,
                end=weekday_end,
                category=GapCategory.UNEXPECTED,
                expected=False,
            ),
        ],
    )

    assert report.total_missing_intervals == 4
    assert report.expected_market_gaps == 1
    assert report.unexpected_gaps == 3


def test_report_defaults_to_empty_gap_classifications() -> None:
    report = DatasetCoverageReport(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        row_count=10,
        start_time=datetime(2026, 1, 1),
        end_time=datetime(2026, 1, 1, 9),
        coverage_ratio=1.0,
    )

    assert report.gap_classifications == []
    assert report.total_missing_intervals == 0
    assert report.expected_market_gaps == 0
    assert report.unexpected_gaps == 0
