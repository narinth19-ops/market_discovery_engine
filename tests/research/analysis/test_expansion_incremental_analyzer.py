from __future__ import annotations

import pandas as pd
import pytest

from src.research.analysis.expansion_incremental_analyzer import (
    ExpansionIncrementalAnalyzer,
)


def test_analyzer_returns_expected_columns() -> None:
    expansion = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__session=Asia__weekday=Monday",
            ],
            "base_candidate": [
                "atr_regime=high__session=Asia",
            ],
            "added_dimension": [
                "weekday",
            ],
            "added_value": [
                "Monday",
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__session=Asia__weekday=Monday",
                "atr_regime=high__session=Asia",
            ],
            "mean_r": [
                0.04,
                0.03,
            ],
            "profit_factor": [
                1.10,
                1.05,
            ],
            "count": [
                100,
                200,
            ],
        }
    )

    stability = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__session=Asia__weekday=Monday",
                "atr_regime=high__session=Asia",
            ],
            "stability_score": [
                0.90,
                0.80,
            ],
        }
    )

    result = ExpansionIncrementalAnalyzer().analyze(
        expansion_candidates=expansion,
        walk_forward=walk_forward,
        stability=stability,
    )

    assert list(result.columns) == [
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "base_mean_r",
        "expansion_mean_r",
        "return_gain",
        "base_profit_factor",
        "expansion_profit_factor",
        "profit_factor_gain",
        "base_count",
        "expansion_count",
        "incremental_edge_score",
        "base_stability_score",
        "expansion_stability_score",
        "stability_gain",
    ]


def test_analyzer_calculates_incremental_gain() -> None:
    expansion = pd.DataFrame(
        {
            "candidate": [
                "child",
            ],
            "base_candidate": [
                "parent",
            ],
            "added_dimension": [
                "session",
            ],
            "added_value": [
                "Asia",
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "child",
                "parent",
            ],
            "mean_r": [
                0.05,
                0.03,
            ],
            "profit_factor": [
                1.10,
                1.05,
            ],
            "count": [
                100,
                200,
            ],
        }
    )

    result = ExpansionIncrementalAnalyzer().analyze(
        expansion_candidates=expansion,
        walk_forward=walk_forward,
    )

    row = result.iloc[0]

    assert row["return_gain"] == pytest.approx(0.02)
    assert row["profit_factor_gain"] == pytest.approx(0.05)
    assert row["incremental_edge_score"] == pytest.approx(0.07)


def test_analyzer_rejects_missing_expansion_columns() -> None:
    expansion = pd.DataFrame(
        {
            "candidate": [
                "child",
            ],
        }
    )

    with pytest.raises(
        ValueError,
        match="expansion candidates missing required columns",
    ):
        ExpansionIncrementalAnalyzer().analyze(
            expansion_candidates=expansion,
            walk_forward=pd.DataFrame(),
        )


def test_analyzer_rejects_missing_walk_forward_columns() -> None:
    expansion = pd.DataFrame(
        {
            "candidate": [
                "child",
            ],
            "base_candidate": [
                "parent",
            ],
            "added_dimension": [
                "session",
            ],
            "added_value": [
                "Asia",
            ],
        }
    )

    with pytest.raises(
        ValueError,
        match="walk forward missing required columns",
    ):
        ExpansionIncrementalAnalyzer().analyze(
            expansion_candidates=expansion,
            walk_forward=pd.DataFrame(
                {
                    "candidate": [
                        "child",
                    ]
                }
            ),
        )


def test_analyzer_includes_stability_comparison() -> None:
    expansion = pd.DataFrame(
        {
            "candidate": [
                "child",
            ],
            "base_candidate": [
                "parent",
            ],
            "added_dimension": [
                "session",
            ],
            "added_value": [
                "Asia",
            ],
            "base_stability_score": [
                0.80,
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "child",
                "parent",
            ],
            "mean_r": [
                0.05,
                0.03,
            ],
            "profit_factor": [
                1.10,
                1.05,
            ],
            "count": [
                100,
                200,
            ],
        }
    )

    stability = pd.DataFrame(
        {
            "candidate": [
                "child",
            ],
            "stability_score": [
                0.90,
            ],
        }
    )

    result = ExpansionIncrementalAnalyzer().analyze(
        expansion_candidates=expansion,
        walk_forward=walk_forward,
        stability=stability,
    )

    row = result.iloc[0]

    assert row["expansion_stability_score"] == pytest.approx(
        0.90
    )

    assert row["stability_gain"] == pytest.approx(
        0.10
    )
