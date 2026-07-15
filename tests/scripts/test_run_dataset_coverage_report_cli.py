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



def test_format_report_contains_gap_summary():

    report = type(
        "Report",
        (),
        {
            "symbol": "XAUUSD",
            "timeframe": "1h",
            "source": "twelve_data",
            "row_count": 4668,
            "coverage_ratio": 0.9965841161400513,
            "missing_intervals": [object()] * 25,
            "total_missing_intervals": 25,
            "expected_market_gaps": 25,
            "unexpected_gaps": 0,
        },
    )()

    output = format_report(report)

    assert "Total missing intervals" in output
    assert "25" in output
    assert "Expected market gaps" in output
    assert "Unexpected gaps" in output
    assert "0" in output
