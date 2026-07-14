from src.research.reporting.validated_edge_report_builder import (
    ValidatedEdgeReportBuilder,
)

from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
    ValidatedEdgeResult,
)


def test_report_supports_multiple_candidates() -> None:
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
        ValidatedEdgeResult(
            candidate_id="candidate_b",
            statistical_score=90.0,
            robustness_score=85.0,
            economic_score=80.0,
            reliability_score=95.0,
            final_score=85.0,
            classification=(
                ValidatedEdgeClassification.STRONG_EDGE
            ),
        ),
    ]

    report = (
        ValidatedEdgeReportBuilder()
        .build(results)
    )

    frame = report.to_frame()

    assert report.count == 2

    assert list(frame.columns) == [
        "candidate_id",
        "statistical_score",
        "robustness_score",
        "economic_score",
        "reliability_score",
        "final_score",
        "classification",
    ]


def test_builder_does_not_mutate_results() -> None:
    results = []

    report = (
        ValidatedEdgeReportBuilder()
        .build(results)
    )

    assert report.results is results
