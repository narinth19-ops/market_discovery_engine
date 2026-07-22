from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import Candidate
from src.research.statistics.validation.streaming_candidate_validation_runner import (
    StreamingCandidateValidationRunner,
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
                                    "2024-01-01 10:01:00",
                                    "2024-01-01 10:02:00",
                                ]
                            ),
                            "outcome_value": [
                                1.0,
                                1.0,
                                1.0,
                            ],
                            "atr": [
                                10.0,
                                20.0,
                                30.0,
                            ],
                            "session": [
                                "london",
                                "london",
                                "london",
                            ],
                            "weekday": [
                                "Monday",
                                "Monday",
                                "Monday",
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
                                    "2025-01-01 10:01:00",
                                ]
                            ),
                            "outcome_value": [
                                -0.5,
                                1.0,
                            ],
                            "atr": [
                                100.0,
                                110.0,
                            ],
                            "session": [
                                "london",
                                "london",
                            ],
                            "weekday": [
                                "Wednesday",
                                "Wednesday",
                            ],
                        }
                    ),
                ),
            ]
        )


def test_streaming_runner_returns_validation_result():
    runner = StreamingCandidateValidationRunner()

    result = runner.validate(
        [
            Candidate(
                name="session=london",
                filters={
                    "session": "london",
                },
            )
        ],
        FakeRepository(),
    )

    assert len(result) == 1

    assert (
        result.iloc[0]["candidate"]
        == "session=london"
    )

    assert (
        result.iloc[0]["sample_size"]
        == 2
    )


def test_streaming_runner_supports_walk_forward_regime_filters():
    runner = StreamingCandidateValidationRunner()

    result = runner.validate(
        [
            Candidate(
                name="atr_regime=high",
                filters={
                    "atr_regime": "high",
                },
            )
        ],
        FakeRepository(),
    )

    assert len(result) == 1


def test_streaming_runner_matches_expected_candidate_sample_size():
    runner = StreamingCandidateValidationRunner()

    result = runner.validate(
        [
            Candidate(
                name="session=london",
                filters={
                    "session": "london",
                },
            )
        ],
        FakeRepository(),
    )

    assert (
        result.iloc[0]["sample_size"]
        == 2
    )

    assert (
        result.iloc[0]["mean_return"]
        == 0.25
    )


def test_streaming_runner_matches_cached_candidate_sample_size():
    runner = StreamingCandidateValidationRunner()

    result = runner.validate(
        [
            Candidate(
                name="session=london",
                filters={
                    "session": "london",
                },
            )
        ],
        FakeRepository(),
    )

    row = result.iloc[0]

    assert row["sample_size"] == 2
    assert row["mean_return"] == 0.25
    assert row["candidate"] == "session=london"


def test_streaming_runner_supports_cached_session_labels():
    class CachedSessionRepository:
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
                                        "2024-01-01 10:01:00",
                                    ]
                                ),
                                "outcome_value": [
                                    1.0,
                                    1.0,
                                ],
                                "atr": [
                                    10.0,
                                    20.0,
                                ],
                                "session": [
                                    "London",
                                    "London",
                                ],
                                "weekday": [
                                    "Monday",
                                    "Monday",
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
                                        "2025-01-01 10:01:00",
                                    ]
                                ),
                                "outcome_value": [
                                    -0.5,
                                    1.0,
                                ],
                                "atr": [
                                    100.0,
                                    110.0,
                                ],
                                "session": [
                                    "London",
                                    "London",
                                ],
                                "weekday": [
                                    "Wednesday",
                                    "Wednesday",
                                ],
                            }
                        ),
                    ),
                ]
            )

    result = StreamingCandidateValidationRunner().validate(
        [
            Candidate(
                name="session=London",
                filters={
                    "session": "London",
                },
            )
        ],
        CachedSessionRepository(),
    )

    assert len(result) == 1
    assert result.iloc[0]["candidate"] == "session=London"
    assert result.iloc[0]["sample_size"] == 2
    assert result.iloc[0]["mean_return"] == 0.25


def test_streaming_runner_skips_zero_variance_candidate():
    class ZeroVarianceRepository:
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
                                        "2024-01-01 10:01:00",
                                    ]
                                ),
                                "outcome_value": [1.0, -1.0],
                                "atr": [10.0, 20.0],
                                "session": ["London", "Asia"],
                                "weekday": ["Monday", "Monday"],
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
                                        "2025-01-01 10:01:00",
                                        "2025-01-01 10:02:00",
                                        "2025-01-01 10:03:00",
                                    ]
                                ),
                                "outcome_value": [
                                    1.0,
                                    1.0,
                                    -1.0,
                                    1.0,
                                ],
                                "atr": [
                                    100.0,
                                    110.0,
                                    120.0,
                                    130.0,
                                ],
                                "session": [
                                    "London",
                                    "London",
                                    "Asia",
                                    "Asia",
                                ],
                                "weekday": [
                                    "Wednesday",
                                    "Wednesday",
                                    "Wednesday",
                                    "Wednesday",
                                ],
                            }
                        ),
                    ),
                ]
            )

    result = StreamingCandidateValidationRunner().validate(
        [
            Candidate(
                name="session=London",
                filters={"session": "London"},
            ),
            Candidate(
                name="session=Asia",
                filters={"session": "Asia"},
            ),
        ],
        ZeroVarianceRepository(),
    )

    assert result["candidate"].tolist() == [
        "session=Asia",
    ]
