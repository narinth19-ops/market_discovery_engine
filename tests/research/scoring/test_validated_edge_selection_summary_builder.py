from __future__ import annotations

import pandas as pd

from src.research.scoring.validated_edge_selection_summary_builder import (
    ValidatedEdgeSelectionSummaryBuilder,
)


def _selection_report() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": "candidate_a",
                "selected": True,
                "failed_rules": "",
            },
            {
                "candidate": "candidate_b",
                "selected": False,
                "failed_rules": (
                    "adjusted_p_value;"
                    "forward_mean_r"
                ),
            },
            {
                "candidate": "candidate_c",
                "selected": False,
                "failed_rules": (
                    "forward_mean_r;"
                    "stability_score"
                ),
            },
            {
                "candidate": "candidate_d",
                "selected": False,
                "failed_rules": (
                    "adjusted_p_value"
                ),
            },
        ]
    )


def test_build_selection_summary() -> None:
    result = (
        ValidatedEdgeSelectionSummaryBuilder()
        .build_selection_summary(
            _selection_report()
        )
    )

    expected = pd.DataFrame(
        [
            {
                "metric": "total_candidates",
                "value": 4.0,
            },
            {
                "metric": "selected_candidates",
                "value": 1.0,
            },
            {
                "metric": "rejected_candidates",
                "value": 3.0,
            },
            {
                "metric": "selection_rate",
                "value": 0.25,
            },
        ]
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_build_failure_summary_counts_each_failed_rule() -> None:
    result = (
        ValidatedEdgeSelectionSummaryBuilder()
        .build_failure_summary(
            _selection_report()
        )
    )

    expected = pd.DataFrame(
        [
            {
                "failed_rule": (
                    "adjusted_p_value"
                ),
                "rejected_candidates": 2,
                "rejected_ratio": 2 / 3,
            },
            {
                "failed_rule": (
                    "forward_mean_r"
                ),
                "rejected_candidates": 2,
                "rejected_ratio": 2 / 3,
            },
            {
                "failed_rule": (
                    "stability_score"
                ),
                "rejected_candidates": 1,
                "rejected_ratio": 1 / 3,
            },
        ]
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_failure_summary_ignores_selected_rows() -> None:
    report = _selection_report().copy()

    report.loc[
        report["candidate"] == "candidate_a",
        "failed_rules",
    ] = "forward_profit_factor"

    result = (
        ValidatedEdgeSelectionSummaryBuilder()
        .build_failure_summary(
            report
        )
    )

    assert (
        "forward_profit_factor"
        not in result["failed_rule"].tolist()
    )


def test_failure_summary_is_empty_when_all_selected() -> None:
    report = pd.DataFrame(
        [
            {
                "candidate": "candidate_a",
                "selected": True,
                "failed_rules": "",
            },
            {
                "candidate": "candidate_b",
                "selected": True,
                "failed_rules": "",
            },
        ]
    )

    result = (
        ValidatedEdgeSelectionSummaryBuilder()
        .build_failure_summary(
            report
        )
    )

    expected = pd.DataFrame(
        columns=[
            "failed_rule",
            "rejected_candidates",
            "rejected_ratio",
        ]
    ).astype(
        {
            "failed_rule": "object",
            "rejected_candidates": "int64",
            "rejected_ratio": "float64",
        }
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_builder_rejects_missing_columns() -> None:
    report = pd.DataFrame(
        [
            {
                "candidate": "candidate_a",
            }
        ]
    )

    builder = (
        ValidatedEdgeSelectionSummaryBuilder()
    )

    for method in (
        builder.build_selection_summary,
        builder.build_failure_summary,
    ):
        try:
            method(
                report
            )
        except ValueError as error:
            assert str(error) == (
                "Missing required selection report "
                "columns: failed_rules, selected"
            )
        else:
            raise AssertionError(
                "Expected ValueError"
            )
