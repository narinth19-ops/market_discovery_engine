from scripts.run_dataset_coverage_report import (
    format_report,
)


def test_format_report_contains_dataset_info():

    report = type(
        "Report",
        (),
        {
            "symbol": "XAUUSD",
            "timeframe": "1h",
            "source": "twelve_data",
            "row_count": 100,
            "coverage_ratio": 1.0,
            "missing_intervals": [],
        },
    )()

    output = format_report(report)

    assert "XAUUSD" in output
    assert "100" in output
    assert "1.0" in output
