from src.research.reporting.validated_edge_report import (
    ValidatedEdgeReport,
)

from src.research.reporting.validated_edge_report_builder import (
    ValidatedEdgeReportBuilder,
)

from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
    ValidatedEdgeResult,
)


def test_report_builder_creates_report() -> None:
    results = [
        ValidatedEdgeResult(
            candidate_id="candidate_a",
            statistical_score=80.0,
            robustness_score=75.0,
            economic_score=70.0,
            reliability_score=90.0,
            final_score=76.0,
            classification=(
                ValidatedEdgeClassification.VALIDATED_EDGE
            ),
        ),
    ]

    builder = ValidatedEdgeReportBuilder()

    report = builder.build(results)

    assert isinstance(
        report,
        ValidatedEdgeReport,
    )

    assert report.count == 1

    assert (
        report.results[0].candidate_id
        == "candidate_a"
    )
