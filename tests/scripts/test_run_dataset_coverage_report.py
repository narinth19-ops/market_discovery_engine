from scripts.run_dataset_coverage_report import (
    build_report,
)


def test_build_report_returns_dataset_coverage():

    class FakeAnalyzer:

        def analyze(
            self,
            *,
            symbol,
            timeframe,
            source,
        ):
            return {
                "symbol": symbol,
                "timeframe": timeframe,
                "source": source,
            }


    report = build_report(
        analyzer=FakeAnalyzer(),
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
    )

    assert report["symbol"] == "XAUUSD"
    assert report["timeframe"] == "1h"
    assert report["source"] == "twelve_data"
