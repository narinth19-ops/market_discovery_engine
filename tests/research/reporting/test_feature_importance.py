from __future__ import annotations

import math

import pandas as pd

from src.research.reporting.feature_importance import FeatureImportanceReport


def test_feature_importance_aggregates_feature_summary():
    feature_summary = pd.DataFrame(
        {
            "feature": [
                "atr_regime",
                "atr_regime",
                "session",
                "session",
            ],
            "value": [
                "high",
                "low",
                "Asia",
                "London",
            ],
            "count": [100, 80, 120, 120],
            "valid_profit_factor_count": [70, 50, 90, 0],
            "valid_mean_r_count": [75, 55, 95, 0],
            "avg_profit_factor": [1.4, 1.1, 1.2, float("nan")],
            "avg_mean_r": [0.08, 0.02, 0.04, float("nan")],
        }
    )

    result = FeatureImportanceReport().build(feature_summary)

    assert set(result.columns) == {
        "feature",
        "value_count",
        "total_candidate_count",
        "valid_profit_factor_count",
        "valid_mean_r_count",
        "profit_factor_coverage",
        "mean_r_coverage",
        "avg_profit_factor",
        "best_profit_factor",
        "avg_mean_r",
        "best_mean_r",
    }

    atr = result[result["feature"] == "atr_regime"].iloc[0]

    assert atr["value_count"] == 2
    assert atr["total_candidate_count"] == 180
    assert atr["valid_profit_factor_count"] == 120
    assert atr["valid_mean_r_count"] == 130
    assert math.isclose(
        atr["profit_factor_coverage"],
        120 / 180,
    )
    assert math.isclose(
        atr["mean_r_coverage"],
        130 / 180,
    )
    assert math.isclose(
        atr["avg_profit_factor"],
        (1.4 * 70 + 1.1 * 50) / 120,
    )
    assert atr["best_profit_factor"] == 1.4
    assert math.isclose(
        atr["avg_mean_r"],
        (0.08 * 75 + 0.02 * 55) / 130,
    )
    assert atr["best_mean_r"] == 0.08


def test_feature_importance_handles_feature_without_valid_metrics():
    feature_summary = pd.DataFrame(
        {
            "feature": ["session"],
            "value": ["London"],
            "count": [100],
            "valid_profit_factor_count": [0],
            "valid_mean_r_count": [0],
            "avg_profit_factor": [float("nan")],
            "avg_mean_r": [float("nan")],
        }
    )

    result = FeatureImportanceReport().build(feature_summary)
    row = result.iloc[0]

    assert row["profit_factor_coverage"] == 0.0
    assert row["mean_r_coverage"] == 0.0
    assert math.isnan(row["avg_profit_factor"])
    assert math.isnan(row["best_profit_factor"])
    assert math.isnan(row["avg_mean_r"])
    assert math.isnan(row["best_mean_r"])
