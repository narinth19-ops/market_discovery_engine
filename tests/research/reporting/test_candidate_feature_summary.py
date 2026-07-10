from __future__ import annotations

import math

import pandas as pd

from src.research.reporting.feature_summary import CandidateFeatureSummary


def test_candidate_feature_summary_aggregates_feature_values():
    results = pd.DataFrame(
        {
            "candidate": [
                "session=Asia__atr_regime=high",
                "session=Asia__breakout_strength_bucket=Q3",
                "weekday=Monday__atr_regime=high",
            ],
            "profit_factor": [2.0, 3.0, 1.5],
            "mean_r": [0.30, 0.40, 0.20],
        }
    )

    summary = CandidateFeatureSummary().build(results)

    assert set(summary.columns) == {
        "feature",
        "value",
        "count",
        "valid_profit_factor_count",
        "valid_mean_r_count",
        "avg_profit_factor",
        "avg_mean_r",
    }

    asia = summary[
        (summary["feature"] == "session")
        & (summary["value"] == "Asia")
    ].iloc[0]

    assert asia["count"] == 2
    assert asia["valid_profit_factor_count"] == 2
    assert asia["valid_mean_r_count"] == 2
    assert asia["avg_profit_factor"] == 2.5
    assert asia["avg_mean_r"] == 0.35


def test_candidate_feature_summary_reports_missing_metric_counts():
    results = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
                "session=London__weekday=Tuesday",
            ],
            "profit_factor": [float("nan"), float("nan")],
            "mean_r": [float("nan"), float("nan")],
        }
    )

    summary = CandidateFeatureSummary().build(results)

    london = summary[
        (summary["feature"] == "session")
        & (summary["value"] == "London")
    ].iloc[0]

    assert london["count"] == 2
    assert london["valid_profit_factor_count"] == 0
    assert london["valid_mean_r_count"] == 0
    assert math.isnan(london["avg_profit_factor"])
    assert math.isnan(london["avg_mean_r"])


def test_candidate_feature_summary_ignores_missing_values_in_average():
    results = pd.DataFrame(
        {
            "candidate": [
                "session=Asia",
                "session=Asia",
            ],
            "profit_factor": [2.0, float("nan")],
            "mean_r": [0.25, float("nan")],
        }
    )

    summary = CandidateFeatureSummary().build(results)
    asia = summary.iloc[0]

    assert asia["count"] == 2
    assert asia["valid_profit_factor_count"] == 1
    assert asia["valid_mean_r_count"] == 1
    assert asia["avg_profit_factor"] == 2.0
    assert asia["avg_mean_r"] == 0.25
