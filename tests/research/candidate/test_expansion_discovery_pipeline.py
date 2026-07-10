from __future__ import annotations

import pandas as pd

from src.research.candidate.expansion_discovery_pipeline import (
    ExpansionDiscoveryPipeline,
)


class FakeWalkForwardExpansionAdapter:
    def __init__(self) -> None:
        self.received_candidates: pd.DataFrame | None = None
        self.received_observations_by_year: (
            dict[int, pd.DataFrame] | None
        ) = None

    def run(
        self,
        candidates: pd.DataFrame,
        observations_by_year: dict[int, pd.DataFrame],
    ) -> pd.DataFrame:
        self.received_candidates = candidates.copy()
        self.received_observations_by_year = (
            observations_by_year
        )

        return pd.DataFrame(
            {
                "candidate": candidates["candidate"],
                "test_year": [2024] * len(candidates),
                "count": [25] * len(candidates),
                "mean_r": [0.30] * len(candidates),
                "win_rate": [0.60] * len(candidates),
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
            "expanded_filter": [
                {
                    "session": "London",
                    "weekday": "Monday",
                    "atr_regime": "high",
                    "breakout_strength_bucket": "Q4",
                },
                {
                    "session": "NewYork",
                    "weekday": "Tuesday",
                    "atr_regime": "mid",
                    "breakout_strength_bucket": "Q3",
                },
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
            "outcome_metadata": [
                {
                    "atr": 10.0,
                },
                {
                    "atr": 11.0,
                },
            ],
        }
    )


def make_observations_by_year() -> dict[int, pd.DataFrame]:
    return {
        2024: make_observations(),
    }


def test_run_delegates_to_walk_forward_adapter() -> None:
    adapter = FakeWalkForwardExpansionAdapter()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_adapter=adapter,
    )

    expansions = make_expansions()
    observations_by_year = make_observations_by_year()

    result = pipeline.run(
        expansions=expansions,
        observations_by_year=observations_by_year,
    )

    assert adapter.received_candidates is not None
    assert adapter.received_observations_by_year is not None

    pd.testing.assert_frame_equal(
        adapter.received_candidates,
        expansions,
    )

    assert (
        adapter.received_observations_by_year
        is observations_by_year
    )

    assert len(result) == 2
    assert list(result["candidate"]) == list(
        expansions["candidate"]
    )


def test_run_preserves_expansion_metadata() -> None:
    adapter = FakeWalkForwardExpansionAdapter()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_adapter=adapter,
    )

    result = pipeline.run(
        expansions=make_expansions(),
        observations_by_year=make_observations_by_year(),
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
    adapter = FakeWalkForwardExpansionAdapter()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_adapter=adapter,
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
            observations_by_year=make_observations_by_year(),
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
    adapter = FakeWalkForwardExpansionAdapter()

    pipeline = ExpansionDiscoveryPipeline(
        walk_forward_adapter=adapter,
    )

    expansions = pd.DataFrame(
        columns=[
            "candidate",
            "expanded_filter",
            "base_candidate",
            "added_dimension",
            "added_value",
        ]
    )

    result = pipeline.run(
        expansions=expansions,
        observations_by_year=make_observations_by_year(),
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

    assert adapter.received_candidates is None
