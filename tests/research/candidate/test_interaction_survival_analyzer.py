from __future__ import annotations

import pandas as pd
import pytest

from src.research.candidate.interaction_survival_analyzer import (
    InteractionSurvivalAnalyzer,
)


def test_summarize_groups_rows_by_candidate() -> None:
    analyzer = InteractionSurvivalAnalyzer()

    data = pd.DataFrame(
        {
            "candidate": [
                "A",
                "A",
                "B",
                "B",
                "B",
            ],
            "test_year": [
                2018,
                2019,
                2018,
                2019,
                2020,
            ],
            "mean_r": [
                0.2,
                0.4,
                0.1,
                0.2,
                0.3,
            ],
            "profit_factor": [
                1.2,
                1.4,
                0.9,
                1.1,
                1.5,
            ],
        }
    )

    result = analyzer.summarize(data)

    assert list(result["candidate"]) == ["B", "A"]

    assert list(result["years"]) == [3, 2]

    assert list(result["rows"]) == [3, 2]


def test_summarize_aggregates_performance_metrics() -> None:
    analyzer = InteractionSurvivalAnalyzer()

    data = pd.DataFrame(
        {
            "candidate": ["A", "A", "A"],
            "test_year": [2018, 2019, 2020],
            "mean_r": [0.1, 0.2, 0.3],
            "profit_factor": [1.0, 1.5, 2.0],
        }
    )

    result = analyzer.summarize(data)

    row = result.iloc[0]

    assert row["mean_r"] == pytest.approx(0.2)
    assert row["avg_profit_factor"] == pytest.approx(1.5)
    assert row["min_profit_factor"] == pytest.approx(1.0)


def test_summarize_calculates_mean_r_std() -> None:
    analyzer = InteractionSurvivalAnalyzer()

    data = pd.DataFrame(
        {
            "candidate": ["A", "A", "A"],
            "test_year": [2018, 2019, 2020],
            "mean_r": [0.1, 0.2, 0.3],
            "profit_factor": [1.0, 1.0, 1.0],
        }
    )

    result = analyzer.summarize(data)

    row = result.iloc[0]

    assert row["mean_r_std"] == pytest.approx(0.1)


def test_summarize_calculates_robustness_score() -> None:
    analyzer = InteractionSurvivalAnalyzer()

    data = pd.DataFrame(
        {
            "candidate": ["A", "A", "A"],
            "test_year": [2018, 2019, 2020],
            "mean_r": [0.2, 0.2, 0.2],
            "profit_factor": [1.5, 1.5, 1.5],
        }
    )

    result = analyzer.summarize(data)

    row = result.iloc[0]

    assert row["robustness_score"] == pytest.approx(4.5)
