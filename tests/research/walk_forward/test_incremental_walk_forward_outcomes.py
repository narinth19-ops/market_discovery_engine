from __future__ import annotations

import pandas as pd

from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


def test_incremental_walk_forward_collects_candidate_test_outcomes() -> None:
    engine = IncrementalWalkForward(
        collect_outcomes=True,
    )

    year_2024 = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00:00",
                    "2024-01-01 10:01:00",
                ]
            ),
            "outcome_value": [
                1.0,
                -1.0,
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

    year_2025 = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2025-01-01 10:00:00",
                    "2025-01-01 10:01:00",
                ]
            ),
            "outcome_value": [
                2.0,
                -0.5,
            ],
            "outcome_metadata": [
                {
                    "atr": 12.0,
                },
                {
                    "atr": 13.0,
                },
            ],
        }
    )

    engine.process_year(
        year=2024,
        observations=year_2024,
    )

    engine.process_year(
        year=2025,
        observations=year_2025,
    )

    outcomes = engine.collected_outcomes()

    assert list(outcomes) == [
        2.0,
        -0.5,
    ]
