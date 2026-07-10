from __future__ import annotations

import pandas as pd

from src.research.candidate.expansion_evaluator import (
    ExpansionEvaluator,
    ExpansionEvaluatorConfig,
)


def test_evaluate_four_way_candidate() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "London",
                "London",
                "London",
                "NewYork",
            ],
            "weekday": [
                "Monday",
                "Monday",
                "Tuesday",
                "Monday",
            ],
            "atr_regime": [
                "high",
                "high",
                "high",
                "high",
            ],
            "breakout_strength_bucket": [
                "Q4",
                "Q4",
                "Q4",
                "Q4",
            ],
            "outcome_value": [
                1.0,
                -0.5,
                0.8,
                1.2,
            ],
        }
    )

    expansions = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                )
            ],
            "base_candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                )
            ],
            "added_dimension": [
                "breakout_strength_bucket"
            ],
            "added_value": [
                "Q4"
            ],
        }
    )

    evaluator = ExpansionEvaluator()

    result = evaluator.evaluate(
        observations=observations,
        expansions=expansions,
    )

    assert len(result) == 1

    row = result.iloc[0]

    assert row["candidate"] == expansions.iloc[0]["candidate"]
    assert row["sample_size"] == 2
    assert row["mean_outcome"] == 0.25
    assert row["win_rate"] == 0.5


def test_evaluate_multiple_four_way_candidates() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "London",
                "London",
                "NewYork",
                "NewYork",
            ],
            "weekday": [
                "Monday",
                "Tuesday",
                "Monday",
                "Tuesday",
            ],
            "atr_regime": [
                "high",
                "high",
                "mid",
                "mid",
            ],
            "breakout_strength_bucket": [
                "Q4",
                "Q4",
                "Q3",
                "Q3",
            ],
            "outcome_value": [
                1.0,
                -0.5,
                0.4,
                -0.2,
            ],
        }
    )

    expansions = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
                (
                    "session=NewYork"
                    "__weekday=Monday"
                    "__atr_regime=mid"
                    "__breakout_strength_bucket=Q3"
                ),
            ],
            "base_candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                ),
                (
                    "session=NewYork"
                    "__weekday=Monday"
                    "__atr_regime=mid"
                ),
            ],
            "added_dimension": [
                "breakout_strength_bucket",
                "breakout_strength_bucket",
            ],
            "added_value": [
                "Q4",
                "Q3",
            ],
        }
    )

    evaluator = ExpansionEvaluator()

    result = evaluator.evaluate(
        observations=observations,
        expansions=expansions,
    )

    assert len(result) == 2

    assert list(result["sample_size"]) == [1, 1]
    assert list(result["mean_outcome"]) == [1.0, 0.4]
    assert list(result["win_rate"]) == [1.0, 1.0]


def test_evaluate_marks_candidate_below_minimum_samples() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "London",
                "London",
            ],
            "weekday": [
                "Monday",
                "Monday",
            ],
            "atr_regime": [
                "high",
                "high",
            ],
            "breakout_strength_bucket": [
                "Q4",
                "Q4",
            ],
            "outcome_value": [
                1.0,
                -0.5,
            ],
        }
    )

    expansions = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                )
            ],
            "base_candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                )
            ],
            "added_dimension": [
                "breakout_strength_bucket"
            ],
            "added_value": [
                "Q4"
            ],
        }
    )

    evaluator = ExpansionEvaluator(
        ExpansionEvaluatorConfig(
            min_samples=3,
        )
    )

    result = evaluator.evaluate(
        observations=observations,
        expansions=expansions,
    )

    row = result.iloc[0]

    assert row["sample_size"] == 2
    assert bool(row["meets_min_samples"]) is False


def test_evaluate_marks_candidate_meeting_minimum_samples() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "London",
                "London",
            ],
            "weekday": [
                "Monday",
                "Monday",
            ],
            "atr_regime": [
                "high",
                "high",
            ],
            "breakout_strength_bucket": [
                "Q4",
                "Q4",
            ],
            "outcome_value": [
                1.0,
                -0.5,
            ],
        }
    )

    expansions = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                )
            ],
            "base_candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                )
            ],
            "added_dimension": [
                "breakout_strength_bucket"
            ],
            "added_value": [
                "Q4"
            ],
        }
    )

    evaluator = ExpansionEvaluator(
        ExpansionEvaluatorConfig(
            min_samples=2,
        )
    )

    result = evaluator.evaluate(
        observations=observations,
        expansions=expansions,
    )

    row = result.iloc[0]

    assert bool(row["meets_min_samples"]) is True
