from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import Candidate
from src.research.statistics.validation.walk_forward_outcome_cache import (
    WalkForwardOutcomeCacheBuilder,
)


class FakeRepository:
    def iter_years(self):
        return iter(
            [
                (
                    2024,
                    pd.DataFrame(
                        {
                            "timestamp": pd.to_datetime(
                                [
                                    "2024-01-01 10:00:00",
                                ]
                            ),
                            "outcome_value": [
                                1.0,
                            ],
                            "outcome_metadata": [
                                {
                                    "atr": 10.0,
                                },
                            ],
                            "session": [
                                "london",
                            ],
                        }
                    ),
                ),
                (
                    2025,
                    pd.DataFrame(
                        {
                            "timestamp": pd.to_datetime(
                                [
                                    "2025-01-01 10:00:00",
                                ]
                            ),
                            "outcome_value": [
                                -0.5,
                            ],
                            "outcome_metadata": [
                                {
                                    "atr": 11.0,
                                },
                            ],
                            "session": [
                                "london",
                            ],
                        }
                    ),
                ),
            ]
        )


def test_builder_returns_walk_forward_test_outcomes():
    builder = WalkForwardOutcomeCacheBuilder()

    candidates = [
        Candidate(
            name="session=london",
            filters={
                "session": "london",
            },
        )
    ]

    result = builder.build(
        candidates,
        FakeRepository(),
    )

    assert result["candidate"].tolist() == [
        "session=london",
    ]

    assert result["test_year"].tolist() == [
        2025,
    ]

    assert result["outcome_value"].tolist() == [
        -0.5,
    ]
