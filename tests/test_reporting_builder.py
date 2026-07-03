from src.reporting import build_research_report
from src.research.result import ResearchResult


def test_build_research_report_from_significant_result():
    result = ResearchResult(
        hypothesis="session_effect",
        sample_size=120,
        statistic=2.45,
        p_value=0.012,
        significant=True,
        notes="London session differs from Asia session.",
    )

    report = build_research_report(result)

    assert report.title == "session_effect"
    assert report.summary == "Hypothesis 'session_effect' is significant."
    assert report.metadata["hypothesis"] == "session_effect"
    assert report.metadata["significant"] is True
    assert len(report.sections) == 1

    section = report.sections[0]
    assert section.title == "Statistical Result"
    assert section.content["sample_size"] == 120
    assert section.content["statistic"] == 2.45
    assert section.content["p_value"] == 0.012
    assert section.content["significant"] is True
    assert section.content["notes"] == "London session differs from Asia session."


def test_build_research_report_from_non_significant_result():
    result = ResearchResult(
        hypothesis="weekday_effect",
        sample_size=80,
        statistic=0.31,
        p_value=0.756,
        significant=False,
        notes="No weekday effect detected.",
    )

    report = build_research_report(result)

    assert report.title == "weekday_effect"
    assert report.summary == "Hypothesis 'weekday_effect' is not significant."
    assert report.metadata["significant"] is False
    assert report.sections[0].content["p_value"] == 0.756
