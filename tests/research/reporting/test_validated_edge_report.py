import pandas as pd

from src.research.reporting.validated_edge_report import (
    ValidatedEdgeReport,
)

from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
    ValidatedEdgeResult,
)


def test_validated_edge_report_contract() -> None:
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
        )
    ]

    report = ValidatedEdgeReport(
        results
    )

    assert report.count == 1

    frame = report.to_frame()

    assert isinstance(
        frame,
        pd.DataFrame,
    )

    assert frame.iloc[0]["candidate_id"] == (
        "candidate_a"
    )

    assert frame.iloc[0]["final_score"] == 76.0
