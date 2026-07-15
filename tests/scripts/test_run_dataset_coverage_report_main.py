from scripts import run_dataset_coverage_report


def test_main_uses_analyzer_builder(
    monkeypatch,
):

    called = {
        "value": False
    }

    def fake_build_analyzer():
        called["value"] = True

        class Analyzer:
            def analyze(
                self,
                *,
                symbol,
                timeframe,
                source,
            ):
                return type(
                    "Report",
                    (),
                    {
                        "symbol": symbol,
                        "timeframe": timeframe,
                        "source": source,
                        "row_count": 1,
                        "coverage_ratio": 1.0,
                        "missing_intervals": [],
                    },
                )()

        return Analyzer()

    monkeypatch.setattr(
        run_dataset_coverage_report,
        "build_analyzer",
        fake_build_analyzer,
    )

    run_dataset_coverage_report.main()

    assert called["value"] is True
