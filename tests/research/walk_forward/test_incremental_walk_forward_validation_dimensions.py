from __future__ import annotations

import pandas as pd

from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


def test_process_year_supports_static_candidate_dimensions():
    engine = IncrementalWalkForward(
        collect_outcomes=True,
    )

    training_observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00:00",
                ]
            ),
            "outcome_value": [
                0.5,
            ],
            "outcome_metadata": [
                {
                    "atr": 10.0,
                },
            ],
            "session": [
                "london",
            ],
            "weekday": [
                "Monday",
            ],
            "pdl_distance_bucket": [
                "above",
            ],
        }
    )

    test_observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2025-01-01 10:00:00",
                    "2025-01-01 10:01:00",
                ]
            ),
            "outcome_value": [
                1.0,
                -0.5,
            ],
            "outcome_metadata": [
                {
                    "atr": 11.0,
                },
                {
                    "atr": 12.0,
                },
            ],
            "session": [
                "london",
                "london",
            ],
            "weekday": [
                "Wednesday",
                "Wednesday",
            ],
            "pdl_distance_bucket": [
                "above",
                "below",
            ],
        }
    )

    candidate_filter = {
        "pdl_distance_bucket": "above",
    }

    engine.process_year(
        year=2024,
        observations=training_observations,
        candidate_filter=candidate_filter,
    )

    engine.process_year(
        year=2025,
        observations=test_observations,
        candidate_filter=candidate_filter,
    )

    outcomes = engine.collected_outcomes()

    assert outcomes.tolist() == [
        1.0,
    ]


def test_process_year_supports_walk_forward_parkinson_dimension():
    engine = IncrementalWalkForward(
        collect_outcomes=True,
    )

    training = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 10:00:00",
                    "2024-01-01 10:01:00",
                    "2024-01-01 10:02:00",
                ]
            ),
            "outcome_value": [
                0.1,
                0.2,
                0.3,
            ],
            "outcome_metadata": [
                {"atr": 10.0},
                {"atr": 11.0},
                {"atr": 12.0},
            ],
            "atr": [
                10.0,
                11.0,
                12.0,
            ],
            "parkinson_volatility_20": [
                0.1,
                0.2,
                0.3,
            ],
        }
    )

    test = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2025-01-01 10:00:00",
                ]
            ),
            "outcome_value": [
                1.0,
            ],
            "outcome_metadata": [
                {"atr": 13.0},
            ],
            "atr": [
                13.0,
            ],
            "parkinson_volatility_20": [
                0.9,
            ],
        }
    )

    engine.process_year(
        year=2024,
        observations=training,
        candidate_filter={
            "parkinson_volatility_regime": "high",
        },
    )

    engine.process_year(
        year=2025,
        observations=test,
        candidate_filter={
            "parkinson_volatility_regime": "high",
        },
    )

    assert engine.collected_outcomes().tolist() == [
        1.0,
    ]
