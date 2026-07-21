from __future__ import annotations

import pandas as pd

from src.research.scoring.validated_edge_selection_policy import (
    ValidatedEdgeSelectionPolicy,
)


def _candidate(
    *,
    candidate: str,
    historical_years: int = 10,
    historical_positive_ratio: float = 0.80,
    historical_sample_size: int = 10_000,
    effect_size: float = 0.01,
    adjusted_p_value: float = 0.05,
    forward_sample_size: int = 1_000,
    forward_mean_r: float = 0.01,
    forward_profit_factor: float = 1.01,
    positive_fold_ratio: float = 0.80,
    stability_score: float = 0.75,
    survival_years: int = 11,
    survival_mean_r: float = 0.01,
    survival_avg_profit_factor: float = 1.01,
) -> dict[str, object]:
    return {
        "candidate": candidate,
        "historical_years": historical_years,
        "historical_positive_ratio": (
            historical_positive_ratio
        ),
        "historical_sample_size": (
            historical_sample_size
        ),
        "effect_size": effect_size,
        "adjusted_p_value": adjusted_p_value,
        "forward_sample_size": forward_sample_size,
        "forward_mean_r": forward_mean_r,
        "forward_profit_factor": (
            forward_profit_factor
        ),
        "positive_fold_ratio": positive_fold_ratio,
        "stability_score": stability_score,
        "survival_years": survival_years,
        "survival_mean_r": survival_mean_r,
        "survival_avg_profit_factor": (
            survival_avg_profit_factor
        ),
    }


def test_evaluate_reports_selected_candidate() -> None:
    candidates = pd.DataFrame(
        [
            _candidate(
                candidate="candidate_a",
            )
        ]
    )

    result = (
        ValidatedEdgeSelectionPolicy()
        .evaluate(
            candidates
        )
    )

    assert result["candidate"].tolist() == [
        "candidate_a",
    ]

    assert result["selected"].tolist() == [
        True,
    ]

    assert result["failed_rules"].tolist() == [
        "",
    ]


def test_evaluate_reports_all_failed_rules() -> None:
    candidates = pd.DataFrame(
        [
            _candidate(
                candidate="candidate_b",
                historical_years=9,
                adjusted_p_value=0.06,
                forward_mean_r=0.0,
                forward_profit_factor=1.0,
                stability_score=0.70,
            )
        ]
    )

    result = (
        ValidatedEdgeSelectionPolicy()
        .evaluate(
            candidates
        )
    )

    assert result["selected"].tolist() == [
        False,
    ]

    assert result["failed_rules"].tolist() == [
        (
            "historical_years;"
            "adjusted_p_value;"
            "forward_mean_r;"
            "forward_profit_factor;"
            "stability_score"
        ),
    ]


def test_evaluate_preserves_candidate_metrics() -> None:
    candidates = pd.DataFrame(
        [
            _candidate(
                candidate="candidate_a",
            ),
            _candidate(
                candidate="candidate_b",
                survival_mean_r=0.0,
            ),
        ]
    )

    result = (
        ValidatedEdgeSelectionPolicy()
        .evaluate(
            candidates
        )
    )

    assert list(
        result.columns
    ) == [
        *candidates.columns,
        "selected",
        "failed_rules",
    ]

    pd.testing.assert_frame_equal(
        result.loc[
            :,
            list(candidates.columns),
        ],
        candidates,
    )


def test_select_matches_selected_report_rows() -> None:
    candidates = pd.DataFrame(
        [
            _candidate(
                candidate="candidate_a",
            ),
            _candidate(
                candidate="candidate_b",
                survival_mean_r=0.0,
            ),
        ]
    )

    policy = ValidatedEdgeSelectionPolicy()

    report = policy.evaluate(
        candidates
    )

    selected = policy.select(
        candidates
    )

    expected = (
        report.loc[
            report["selected"],
            list(candidates.columns),
        ]
        .reset_index(
            drop=True
        )
    )

    pd.testing.assert_frame_equal(
        selected,
        expected,
    )
