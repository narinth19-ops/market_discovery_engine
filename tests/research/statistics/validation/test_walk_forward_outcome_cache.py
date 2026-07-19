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
                            "atr": [
                                10.0,
                            ],
                            "range_compression_ratio_20": [
                                0.5,
                            ],
                            "parkinson_volatility_20": [
                                0.001,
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
                            "atr": [
                                11.0,
                            ],
                            "range_compression_ratio_20": [
                                0.6,
                            ],
                            "parkinson_volatility_20": [
                                0.002,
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


def test_builder_supports_walk_forward_regime_filters():
    builder = WalkForwardOutcomeCacheBuilder()

    candidates = [
        Candidate(
            name="atr_regime=mid_atr",
            filters={
                "atr_regime": "mid_atr",
            },
        )
    ]

    result = builder.build(
        candidates,
        FakeRepository(),
    )

    assert "candidate" in result.columns


def test_builder_returns_schema_when_no_candidate_matches():
    builder = WalkForwardOutcomeCacheBuilder()

    candidates = [
        Candidate(
            name="session=newyork",
            filters={
                "session": "newyork",
            },
        )
    ]

    result = builder.build(
        candidates,
        FakeRepository(),
    )

    assert list(result.columns) == [
        "candidate",
        "test_year",
        "outcome_value",
    ]


def test_builder_normalizes_candidate_filter_values():
    builder = WalkForwardOutcomeCacheBuilder()

    candidates = [
        Candidate(
            name="session=London",
            filters={
                "session": "London",
            },
        )
    ]

    result = builder.build(
        candidates,
        FakeRepository(),
    )

    assert result["candidate"].tolist() == [
        "session=London",
    ]


def test_builder_normalizes_atr_regime_filter():
    builder = WalkForwardOutcomeCacheBuilder()

    candidates = [
        Candidate(
            name="atr_regime=high",
            filters={
                "atr_regime": "high",
            },
        )
    ]

    result = builder.build(
        candidates,
        FakeRepository(),
    )

    assert "candidate" in result.columns
