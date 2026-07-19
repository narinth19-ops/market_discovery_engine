from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import Candidate
from src.research.statistics.validation.walk_forward_candidate_outcome_extractor import (
    WalkForwardCandidateOutcomeExtractor,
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
                                    "2024-01-01 02:00:00",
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
                        }
                    ),
                ),
                (
                    2025,
                    pd.DataFrame(
                        {
                            "timestamp": pd.to_datetime(
                                [
                                    "2025-01-01 02:00:00",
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
                        }
                    ),
                ),
            ]
        )


def test_walk_forward_candidate_outcome_extractor_returns_test_outcomes():
    extractor = WalkForwardCandidateOutcomeExtractor()

    candidate = Candidate(
        name="session=Asia",
        filters={
            "session": "Asia",
        },
    )

    outcomes = extractor.extract(
        candidate,
        FakeRepository(),
    )

    assert list(outcomes) == [
        -0.5,
    ]
