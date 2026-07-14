import pandas as pd

from src.research.statistics.validation.report import (
    ValidatedEdgeReportBuilder,
)


def test_report_builder_preserves_bootstrap_metrics():

    ranking_results = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "robustness_score": [
                0.8,
            ],
        }
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "bootstrap_ci_lower": [
                0.05,
            ],
            "bootstrap_ci_upper": [
                0.40,
            ],
            "adjusted_p_value": [
                0.02,
            ],
            "is_significant": [
                True,
            ],
        }
    )

    report = ValidatedEdgeReportBuilder().build(
        ranking_results,
        validation_results,
    )

    assert report[
        "bootstrap_ci_lower"
    ].tolist() == [0.05]

    assert report[
        "bootstrap_ci_upper"
    ].tolist() == [0.40]

    assert report[
        "adjusted_p_value"
    ].tolist() == [0.02]

    assert report[
        "is_significant"
    ].tolist() == [True]
