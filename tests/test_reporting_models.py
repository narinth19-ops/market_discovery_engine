from src.reporting import ReportSection, ResearchReport


def test_create_report():
    report = ResearchReport(
        title="Session Effect",
        summary="London session has higher volatility.",
    )

    assert report.title == "Session Effect"
    assert report.summary.startswith("London")
    assert report.sections == []
    assert report.metadata == {}


def test_report_section():
    section = ReportSection(
        title="Statistics",
        content={
            "sample_size": 1000,
            "p_value": 0.012,
        },
    )

    assert section.title == "Statistics"
    assert section.content["sample_size"] == 1000
