from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import Candidate
from src.research.statistics.validation.walk_forward_candidate_outcome_extractor import (
    WalkForwardCandidateOutcomeExtractor,
)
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
                                {"atr": 10.0},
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
                                {"atr": 11.0},
                            ],
                            "session": [
                                "london",
                            ],
                        }
                    ),
                ),
            ]
        )


def test_cache_builder_matches_original_extractor():
    candidate = Candidate(
        name="session=london",
        filters={
            "session": "london",
        },
    )

    repository = FakeRepository()

    expected = (
        WalkForwardCandidateOutcomeExtractor()
        .extract(
            candidate,
            repository,
        )
        .tolist()
    )

    repository = FakeRepository()

    result = (
        WalkForwardOutcomeCacheBuilder()
        .build(
            [candidate],
            repository,
        )
    )

    actual = result[
        "outcome_value"
    ].tolist()

    assert actual == expected
