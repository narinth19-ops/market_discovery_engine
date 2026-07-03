from __future__ import annotations

from src.reporting.models import ReportSection, ResearchReport
from src.research.result import ResearchResult


def build_research_report(result: ResearchResult) -> ResearchReport:
    summary = (
        f"Hypothesis '{result.hypothesis}' "
        f"is {'significant' if result.significant else 'not significant'}."
    )

    return ResearchReport(
        title=result.hypothesis,
        summary=summary,
        metadata={
            "hypothesis": result.hypothesis,
            "significant": result.significant,
        },
        sections=[
            ReportSection(
                title="Statistical Result",
                content={
                    "sample_size": result.sample_size,
                    "statistic": result.statistic,
                    "p_value": result.p_value,
                    "significant": result.significant,
                    "notes": result.notes,
                },
            )
        ],
    )
