from __future__ import annotations

import pandas as pd

from src.research.candidate.expansion_discovery_pipeline import (
    ExpansionDiscoveryPipeline,
)


class FakeWalkForwardEvaluator:
    def __init__(self) -> None:
        self.received_candidates: pd.DataFrame | None = None
        self.received_observations: pd.DataFrame | None = None

    def evaluate(
        self,
        candidates: pd.DataFrame,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        self.received_candidates = candidates.copy()
        self.received_observations = observations.copy()

        return pd.DataFrame(
            {
                "candidate": candidates["candidate"],
                "test_year": [2024, 2024],
                "count": [25, 18],
                "mean_r": [0.30, -0.10],
                "win_rate": [0.60, 0.44],
            }
        )


def make_expansions() -> pd.DataFrame:
    return pd.DataFrame(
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
                    "__weekday=Tuesday"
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
                    "__weekday=Tuesday"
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


def make_observations() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-02 10:00:00",
                    "2024-01-03 10:00:00",
                ]
            ),
            "outcome_value": [
                1.0,
                -0.5,
            ],
        }
    )


def test_run_delegates_to_walk_forward_evaluator() -> None:
    evaluator = FakeWalkForwardEvaluator()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_evaluator=evaluator,
    )

    expansions = make_expansions()
    observations = make_observations()

    result = pipeline.run(
        expansions=expansions,
        observations=observations,
    )

    assert evaluator.received_candidates is not None
    assert evaluator.received_observations is not None

    pd.testing.assert_frame_equal(
        evaluator.received_candidates,
        expansions,
    )

    pd.testing.assert_frame_equal(
        evaluator.received_observations,
        observations,
    )

    assert len(result) == 2
    assert list(result["candidate"]) == list(
        expansions["candidate"]
    )


def test_run_preserves_expansion_metadata() -> None:
    evaluator = FakeWalkForwardEvaluator()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_evaluator=evaluator,
    )

    result = pipeline.run(
        expansions=make_expansions(),
        observations=make_observations(),
    )

    assert list(result.columns) == [
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "test_year",
        "count",
        "mean_r",
        "win_rate",
    ]

    assert list(result["added_value"]) == [
        "Q4",
        "Q3",
    ]


def test_run_rejects_expansions_without_candidate_column() -> None:
    evaluator = FakeWalkForwardEvaluator()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_evaluator=evaluator,
    )

    expansions = pd.DataFrame(
        {
            "base_candidate": [
                "session=London__weekday=Monday"
            ],
        }
    )

    try:
        pipeline.run(
            expansions=expansions,
            observations=make_observations(),
        )
    except ValueError as error:
        assert str(error) == (
            "expansions is missing required columns: "
            "['candidate']"
        )
    else:
        raise AssertionError(
            "Expected ValueError"
        )


def test_run_returns_empty_result_for_empty_expansions() -> None:
    evaluator = FakeWalkForwardEvaluator()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_evaluator=evaluator,
    )

    expansions = pd.DataFrame(
        columns=[
            "candidate",
            "base_candidate",
            "added_dimension",
            "added_value",
        ]
    )

    result = pipeline.run(
        expansions=expansions,
        observations=make_observations(),
    )

    assert result.empty

    assert list(result.columns) == [
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "test_year",
        "count",
        "mean_r",
        "win_rate",
    ]

    assert evaluator.received_candidates is None
