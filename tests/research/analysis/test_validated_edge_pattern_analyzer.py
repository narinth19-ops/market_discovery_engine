import pandas as pd
import pytest

from src.research.analysis.validated_edge_pattern_analyzer import (
    ValidatedEdgePatternAnalyzer,
)


def _selection_report() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q3",
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                    "__parkinson_volatility_regime=high"
                ),
                "atr_regime=high__breakout_strength_bucket=Q1",
                "atr_regime=high__weekday=Monday",
            ],
            "selected": [
                True,
                True,
                True,
                False,
                False,
            ],
            "historical_mean_r": [
                0.03,
                0.04,
                0.05,
                0.00,
                -0.01,
            ],
            "historical_mean_profit_factor": [
                1.06,
                1.08,
                1.10,
                1.00,
                0.98,
            ],
            "stability_score": [
                0.83,
                0.92,
                0.92,
                0.50,
                0.42,
            ],
            "effect_size": [
                0.02,
                0.03,
                0.04,
                0.00,
                -0.01,
            ],
        }
    )


def test_analyze_returns_expected_columns() -> None:
    analyzer = ValidatedEdgePatternAnalyzer(
        max_pattern_size=3,
    )

    result = analyzer.analyze(
        _selection_report()
    )

    assert result.columns.tolist() == [
        "pattern_size",
        "pattern",
        "validated_edges",
        "all_candidates",
        "validated_support",
        "candidate_support",
        "confidence",
        "lift",
        "mean_historical_r",
        "mean_historical_profit_factor",
        "mean_stability_score",
        "mean_effect_size",
    ]


def test_analyze_counts_single_pattern_support() -> None:
    analyzer = ValidatedEdgePatternAnalyzer(
        max_pattern_size=3,
    )

    result = analyzer.analyze(
        _selection_report()
    )

    row = result.loc[
        result["pattern"].eq("breakout_strength_bucket=Q3")
    ].iloc[0]

    assert row["pattern_size"] == 1
    assert row["validated_edges"] == 2
    assert row["all_candidates"] == 2
    assert row["validated_support"] == pytest.approx(
        2 / 3
    )
    assert row["candidate_support"] == pytest.approx(
        2 / 5
    )
    assert row["confidence"] == pytest.approx(
        1.0
    )
    assert row["lift"] == pytest.approx(
        1.0 / (3 / 5)
    )


def test_analyze_counts_pair_pattern_support() -> None:
    analyzer = ValidatedEdgePatternAnalyzer(
        max_pattern_size=3,
    )

    result = analyzer.analyze(
        _selection_report()
    )

    pattern = (
        "breakout_strength_bucket=Q3"
        "__parkinson_volatility_regime=high"
    )

    row = result.loc[
        result["pattern"].eq(pattern)
    ].iloc[0]

    assert row["pattern_size"] == 2
    assert row["validated_edges"] == 1
    assert row["all_candidates"] == 1
    assert row["validated_support"] == pytest.approx(
        1 / 3
    )
    assert row["candidate_support"] == pytest.approx(
        1 / 5
    )
    assert row["confidence"] == pytest.approx(
        1.0
    )


def test_analyze_aggregates_metrics_from_selected_edges_only() -> None:
    analyzer = ValidatedEdgePatternAnalyzer(
        max_pattern_size=3,
    )

    result = analyzer.analyze(
        _selection_report()
    )

    row = result.loc[
        result["pattern"].eq("atr_regime=high")
    ].iloc[0]

    assert row["validated_edges"] == 3
    assert row["all_candidates"] == 5
    assert row["mean_historical_r"] == pytest.approx(
        0.04
    )
    assert (
        row["mean_historical_profit_factor"]
        == pytest.approx(1.08)
    )
    assert row["mean_stability_score"] == pytest.approx(
        0.89
    )
    assert row["mean_effect_size"] == pytest.approx(
        0.03
    )


def test_analyze_canonicalizes_pattern_order() -> None:
    frame = _selection_report().copy()

    frame.loc[0, "candidate"] = (
        "breakout_strength_bucket=Q3"
        "__atr_regime=high"
    )

    analyzer = ValidatedEdgePatternAnalyzer(
        max_pattern_size=2,
    )

    result = analyzer.analyze(frame)

    pattern = (
        "atr_regime=high"
        "__breakout_strength_bucket=Q3"
    )

    row = result.loc[
        result["pattern"].eq(pattern)
    ].iloc[0]

    assert row["validated_edges"] == 2
    assert row["all_candidates"] == 2


def test_analyze_excludes_patterns_above_max_size() -> None:
    analyzer = ValidatedEdgePatternAnalyzer(
        max_pattern_size=2,
    )

    result = analyzer.analyze(
        _selection_report()
    )

    assert result["pattern_size"].max() == 2


def test_analyze_rejects_missing_required_columns() -> None:
    analyzer = ValidatedEdgePatternAnalyzer()

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        analyzer.analyze(
            pd.DataFrame(
                {
                    "candidate": [
                        "atr_regime=high",
                    ],
                }
            )
        )


def test_analyze_rejects_empty_selection_report() -> None:
    analyzer = ValidatedEdgePatternAnalyzer()

    with pytest.raises(
        ValueError,
        match="must not be empty",
    ):
        analyzer.analyze(
            _selection_report().iloc[0:0]
        )


def test_analyze_does_not_double_count_duplicate_canonical_candidates() -> None:
    frame = pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                ),
                (
                    "breakout_strength_bucket=Q3"
                    "__atr_regime=high"
                ),
                "atr_regime=high__weekday=Monday",
            ],
            "selected": [
                True,
                True,
                False,
            ],
            "historical_mean_r": [
                0.03,
                0.03,
                -0.01,
            ],
            "historical_mean_profit_factor": [
                1.06,
                1.06,
                0.98,
            ],
            "stability_score": [
                0.83,
                0.83,
                0.42,
            ],
            "effect_size": [
                0.02,
                0.02,
                -0.01,
            ],
        }
    )

    analyzer = ValidatedEdgePatternAnalyzer(
        max_pattern_size=2,
    )

    result = analyzer.analyze(frame)

    row = result.loc[
        result["pattern"].eq(
            "atr_regime=high"
            "__breakout_strength_bucket=Q3"
        )
    ].iloc[0]

    assert row["validated_edges"] == 1
    assert row["all_candidates"] == 1
    assert row["validated_support"] == pytest.approx(
        1.0
    )
    assert row["candidate_support"] == pytest.approx(
        1 / 2
    )
    assert row["confidence"] == pytest.approx(
        1.0
    )
    assert row["lift"] == pytest.approx(
        2.0
    )
