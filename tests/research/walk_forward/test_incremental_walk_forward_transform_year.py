from __future__ import annotations

import pandas as pd

from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


def test_transform_year_returns_walk_forward_prepared_observations():
    engine = IncrementalWalkForward()

    observations_2024 = pd.DataFrame(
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
                {"atr": 10.0},
                {"atr": 11.0},
            ],
        }
    )

    observations_2025 = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2025-01-01 10:00:00",
                ]
            ),
            "outcome_value": [
                0.5,
            ],
            "outcome_metadata": [
                {"atr": 12.0},
            ],
        }
    )

    engine.transform_year(
        year=2024,
        observations=observations_2024,
    )

    result = engine.transform_year(
        year=2025,
        observations=observations_2025,
    )

    assert "atr" in result.columns
    assert "session" in result.columns
    assert "weekday" in result.columns
