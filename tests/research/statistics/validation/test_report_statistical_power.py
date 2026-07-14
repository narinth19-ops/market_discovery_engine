import pandas as pd

from src.research.statistics.validation.report import (
    ValidatedEdgeReportBuilder,
)


def test_report_builder_preserves_statistical_power():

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
            "statistical_power": [
                0.85,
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
        "statistical_power"
    ].tolist() == [
        0.85,
    ]

    assert report[
        "adjusted_p_value"
    ].tolist() == [
        0.02,
    ]

    assert report[
        "is_significant"
    ].tolist() == [
        True,
    ]
