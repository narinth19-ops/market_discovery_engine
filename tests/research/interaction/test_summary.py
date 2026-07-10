from __future__ import annotations

import pandas as pd
import pytest

from src.research.interaction.summary import InteractionSummary


def test_interaction_summary_aggregates_two_way_candidates():
    results = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__pdl_distance_bucket=near",
                "atr_regime=high__pdl_distance_bucket=near",
                "atr_regime=low__pdl_distance_bucket=above",
                "session=Asia",
                (
                    "session=Asia__atr_regime=high"
                    "__pdl_distance_bucket=near"
                ),
            ],
            "count": [20, 30, 10, 100, 15],
            "profit_factor": [2.0, 1.5, 0.8, 1.1, 3.0],
            "mean_r": [0.20, 0.10, -0.05, 0.02, 0.30],
        }
    )

    summary = InteractionSummary(depth=2).build(results)

    assert set(summary.columns) == {
        "interaction",
        "feature_a",
        "value_a",
        "feature_b",
        "value_b",
        "candidate_count",
        "total_observations",
        "valid_profit_factor_count",
        "valid_mean_r_count",
        "avg_profit_factor",
        "avg_mean_r",
        "best_profit_factor",
        "best_mean_r",
    }

    interaction = summary[
        summary["interaction"]
        == "atr_regime=high__pdl_distance_bucket=near"
    ].iloc[0]

    assert interaction["candidate_count"] == 2
    assert interaction["total_observations"] == 50
    assert interaction["valid_profit_factor_count"] == 2
    assert interaction["valid_mean_r_count"] == 2
    assert interaction["avg_profit_factor"] == pytest.approx(1.75)
    assert interaction["avg_mean_r"] == pytest.approx(0.15)
    assert interaction["best_profit_factor"] == pytest.approx(2.0)
    assert interaction["best_mean_r"] == pytest.approx(0.20)


def test_interaction_summary_excludes_other_depths():
    results = pd.DataFrame(
        {
            "candidate": [
                "session=Asia",
                "session=Asia__atr_regime=high",
                (
                    "session=Asia__atr_regime=high"
                    "__pdl_distance_bucket=near"
                ),
            ],
            "count": [10, 20, 30],
            "profit_factor": [1.0, 1.5, 2.0],
            "mean_r": [0.0, 0.1, 0.2],
        }
    )

    summary = InteractionSummary(depth=2).build(results)

    assert len(summary) == 1
    assert (
        summary.iloc[0]["interaction"]
        == "session=Asia__atr_regime=high"
    )


def test_interaction_summary_returns_empty_frame_when_no_matches():
    results = pd.DataFrame(
        {
            "candidate": ["session=Asia"],
            "count": [10],
            "profit_factor": [1.0],
            "mean_r": [0.0],
        }
    )

    summary = InteractionSummary(depth=2).build(results)

    assert summary.empty
