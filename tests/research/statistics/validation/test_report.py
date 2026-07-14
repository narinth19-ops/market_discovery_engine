import pandas as pd
import pytest

from src.research.statistics.validation.report import (
    ValidatedEdgeReportBuilder,
)


def test_report_builder_merges_ranking_and_validation_results() -> None:
    ranking_results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
                "candidate_b",
            ],
            "mean_r": [
                0.25,
                0.10,
            ],
            "profit_factor": [
                1.5,
                1.2,
            ],
        }
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
                "candidate_b",
            ],
            "p_value": [
                0.01,
                0.20,
            ],
            "adjusted_p_value": [
                0.02,
                0.30,
            ],
            "is_significant": [
                True,
                False,
            ],
        }
    )

    builder = ValidatedEdgeReportBuilder()

    report = builder.build(
        ranking_results,
        validation_results,
    )

    assert report["candidate"].tolist() == [
        "candidate_a",
        "candidate_b",
    ]

    assert "mean_r" in report.columns
    assert "profit_factor" in report.columns
    assert "p_value" in report.columns
    assert "adjusted_p_value" in report.columns
    assert "is_significant" in report.columns


def test_report_builder_preserves_input_dataframes() -> None:
    ranking_results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
            ],
            "mean_r": [
                0.25,
            ],
        }
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    ranking_original = ranking_results.copy(deep=True)
    validation_original = validation_results.copy(deep=True)

    builder = ValidatedEdgeReportBuilder()

    builder.build(
        ranking_results,
        validation_results,
    )

    pd.testing.assert_frame_equal(
        ranking_results,
        ranking_original,
    )

    pd.testing.assert_frame_equal(
        validation_results,
        validation_original,
    )


def test_report_builder_rejects_missing_candidate_column() -> None:
    ranking_results = pd.DataFrame(
        {
            "mean_r": [
                0.25,
            ],
        }
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    builder = ValidatedEdgeReportBuilder()

    with pytest.raises(ValueError):
        builder.build(
            ranking_results,
            validation_results,
        )


def test_report_builder_handles_empty_ranking_results() -> None:
    ranking_results = pd.DataFrame(
        columns=[
            "candidate",
            "mean_r",
        ]
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    builder = ValidatedEdgeReportBuilder()

    report = builder.build(
        ranking_results,
        validation_results,
    )

    assert report.empty


def test_report_builder_is_stateless() -> None:
    builder = ValidatedEdgeReportBuilder()

    assert vars(builder) == {}
