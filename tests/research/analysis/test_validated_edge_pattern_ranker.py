import pandas as pd
import pytest

from src.research.analysis.validated_edge_pattern_ranker import (
    ValidatedEdgePatternRanker,
)


def _pattern_summary() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "pattern_size": [
                1,
                1,
                2,
            ],
            "pattern": [
                "atr_regime=high",
                "breakout_strength_bucket=Q4",
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
            ],
            "validated_edges": [
                3,
                2,
                2,
            ],
            "all_candidates": [
                5,
                2,
                2,
            ],
            "validated_support": [
                1.0,
                2 / 3,
                2 / 3,
            ],
            "candidate_support": [
                1.0,
                0.4,
                0.4,
            ],
            "confidence": [
                0.6,
                1.0,
                1.0,
            ],
            "lift": [
                1.0,
                5 / 3,
                5 / 3,
            ],
            "mean_historical_r": [
                0.04,
                0.05,
                0.055,
            ],
            "mean_historical_profit_factor": [
                1.08,
                1.10,
                1.12,
            ],
            "mean_stability_score": [
                0.89,
                0.92,
                0.95,
            ],
            "mean_effect_size": [
                0.03,
                0.04,
                0.05,
            ],
        }
    )


def _selection_report() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "candidate_a",
                "candidate_b",
                "candidate_c",
                "candidate_d",
            ],
            "selected": [
                True,
                True,
                True,
                False,
            ],
            "historical_mean_r": [
                0.03,
                0.04,
                0.05,
                -0.01,
            ],
            "historical_mean_profit_factor": [
                1.06,
                1.08,
                1.10,
                0.98,
            ],
            "stability_score": [
                0.83,
                0.89,
                0.92,
                0.40,
            ],
            "effect_size": [
                0.02,
                0.03,
                0.04,
                -0.01,
            ],
        }
    )


def test_rank_returns_expected_columns() -> None:
    ranker = ValidatedEdgePatternRanker()

    result = ranker.rank(
        pattern_summary=_pattern_summary(),
        selection_report=_selection_report(),
    )

    assert result.columns.tolist() == [
        "pattern_rank",
        "pattern_size",
        "pattern",
        "validated_edges",
        "all_candidates",
        "validated_support",
        "candidate_support",
        "confidence",
        "lift",
        "base_validation_rate",
        "posterior_confidence",
        "posterior_lift",
        "support_reliability",
        "mean_historical_r",
        "mean_historical_profit_factor",
        "mean_stability_score",
        "mean_effect_size",
        "historical_r_gain",
        "profit_factor_gain",
        "stability_gain",
        "effect_size_gain",
        "confidence_score",
        "lift_score",
        "historical_r_gain_score",
        "profit_factor_gain_score",
        "stability_gain_score",
        "effect_size_gain_score",
        "pattern_score",
    ]


def test_rank_calculates_gains_against_selected_baseline() -> None:
    ranker = ValidatedEdgePatternRanker()

    result = ranker.rank(
        pattern_summary=_pattern_summary(),
        selection_report=_selection_report(),
    )

    row = result.loc[
        result["pattern"].eq(
            "breakout_strength_bucket=Q4"
        )
    ].iloc[0]

    assert row["historical_r_gain"] == pytest.approx(
        0.01
    )
    assert row["profit_factor_gain"] == pytest.approx(
        0.02
    )
    assert row["stability_gain"] == pytest.approx(
        0.04
    )
    assert row["effect_size_gain"] == pytest.approx(
        0.01
    )


def test_rank_uses_selected_rows_only_for_baseline() -> None:
    ranker = ValidatedEdgePatternRanker()

    result = ranker.rank(
        pattern_summary=_pattern_summary(),
        selection_report=_selection_report(),
    )

    row = result.loc[
        result["pattern"].eq(
            "atr_regime=high"
        )
    ].iloc[0]

    assert row["historical_r_gain"] == pytest.approx(
        0.0
    )
    assert row["profit_factor_gain"] == pytest.approx(
        0.0
    )


def test_rank_normalizes_component_scores_between_zero_and_one() -> None:
    ranker = ValidatedEdgePatternRanker()

    result = ranker.rank(
        pattern_summary=_pattern_summary(),
        selection_report=_selection_report(),
    )

    score_columns = [
        "confidence_score",
        "lift_score",
        "historical_r_gain_score",
        "profit_factor_gain_score",
        "stability_gain_score",
        "effect_size_gain_score",
        "pattern_score",
    ]

    for column in score_columns:
        assert result[column].between(
            0.0,
            1.0,
        ).all()


def test_rank_assigns_highest_score_to_strongest_pattern() -> None:
    ranker = ValidatedEdgePatternRanker()

    result = ranker.rank(
        pattern_summary=_pattern_summary(),
        selection_report=_selection_report(),
    )

    assert result.iloc[0]["pattern"] == (
        "atr_regime=high"
        "__breakout_strength_bucket=Q4"
    )
    assert result.iloc[0]["pattern_rank"] == 1


def test_rank_uses_configured_weights() -> None:
    ranker = ValidatedEdgePatternRanker(
        confidence_weight=1.0,
        lift_weight=0.0,
        historical_r_gain_weight=0.0,
        profit_factor_gain_weight=0.0,
        stability_gain_weight=0.0,
        effect_size_gain_weight=0.0,
    )

    result = ranker.rank(
        pattern_summary=_pattern_summary(),
        selection_report=_selection_report(),
    )

    q4 = result.loc[
        result["pattern"].eq(
            "breakout_strength_bucket=Q4"
        )
    ].iloc[0]

    atr = result.loc[
        result["pattern"].eq(
            "atr_regime=high"
        )
    ].iloc[0]

    assert q4["pattern_score"] > atr["pattern_score"]


def test_rank_rejects_weights_that_do_not_sum_to_one() -> None:
    with pytest.raises(
        ValueError,
        match="weights must sum to 1.0",
    ):
        ValidatedEdgePatternRanker(
            confidence_weight=0.5,
            lift_weight=0.5,
            historical_r_gain_weight=0.5,
        )


def test_rank_rejects_empty_pattern_summary() -> None:
    ranker = ValidatedEdgePatternRanker()

    with pytest.raises(
        ValueError,
        match="pattern summary must not be empty",
    ):
        ranker.rank(
            pattern_summary=_pattern_summary().iloc[0:0],
            selection_report=_selection_report(),
        )


def test_rank_rejects_selection_report_without_selected_edges() -> None:
    selection_report = _selection_report()
    selection_report["selected"] = False

    ranker = ValidatedEdgePatternRanker()

    with pytest.raises(
        ValueError,
        match="must contain selected edges",
    ):
        ranker.rank(
            pattern_summary=_pattern_summary(),
            selection_report=selection_report,
        )


def test_rank_adds_support_adjusted_confidence_metrics() -> None:
    ranker = ValidatedEdgePatternRanker(
        prior_strength=10.0,
    )

    result = ranker.rank(
        pattern_summary=_pattern_summary(),
        selection_report=_selection_report(),
    )

    assert {
        "base_validation_rate",
        "posterior_confidence",
        "posterior_lift",
        "support_reliability",
    }.issubset(
        result.columns
    )


def test_rank_shrinks_single_candidate_pattern_toward_baseline() -> None:
    pattern_summary = pd.DataFrame(
        {
            "pattern_size": [3, 2],
            "pattern": [
                "singleton_pattern",
                "supported_pattern",
            ],
            "validated_edges": [1, 6],
            "all_candidates": [1, 10],
            "validated_support": [0.1, 0.6],
            "candidate_support": [0.01, 0.1],
            "confidence": [1.0, 0.6],
            "lift": [10.0, 6.0],
            "mean_historical_r": [0.08, 0.06],
            "mean_historical_profit_factor": [
                1.16,
                1.12,
            ],
            "mean_stability_score": [0.95, 0.93],
            "mean_effect_size": [0.06, 0.05],
        }
    )

    selection_report = pd.DataFrame(
        {
            "selected": (
                [True] * 10
                + [False] * 90
            ),
            "historical_mean_r": (
                [0.04] * 10
                + [0.00] * 90
            ),
            "historical_mean_profit_factor": (
                [1.08] * 10
                + [1.00] * 90
            ),
            "stability_score": (
                [0.90] * 10
                + [0.50] * 90
            ),
            "effect_size": (
                [0.03] * 10
                + [0.00] * 90
            ),
        }
    )

    ranker = ValidatedEdgePatternRanker(
        prior_strength=10.0,
    )

    result = ranker.rank(
        pattern_summary=pattern_summary,
        selection_report=selection_report,
    )

    singleton = result.loc[
        result["pattern"].eq(
            "singleton_pattern"
        )
    ].iloc[0]

    supported = result.loc[
        result["pattern"].eq(
            "supported_pattern"
        )
    ].iloc[0]

    assert singleton[
        "posterior_confidence"
    ] == pytest.approx(
        2 / 11
    )

    assert supported[
        "posterior_confidence"
    ] == pytest.approx(
        7 / 20
    )

    assert singleton[
        "support_reliability"
    ] == pytest.approx(
        1 / 11
    )

    assert supported[
        "support_reliability"
    ] == pytest.approx(
        0.5
    )

    assert supported[
        "pattern_score"
    ] > singleton[
        "pattern_score"
    ]


def test_rank_rejects_non_positive_prior_strength() -> None:
    with pytest.raises(
        ValueError,
        match="prior_strength must be positive",
    ):
        ValidatedEdgePatternRanker(
            prior_strength=0.0,
        )
