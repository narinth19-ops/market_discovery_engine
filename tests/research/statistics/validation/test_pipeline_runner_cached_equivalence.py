from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.pipeline_runner import (
    StatisticalValidationPipelineRunner,
)


def test_cached_pipeline_returns_same_candidate_results_as_original():
    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=london",
            ],
        }
    )

    class Repository:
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
                                    0.5,
                                ],
                                "outcome_metadata": [
                                    {"atr": 10.0},
                                    {"atr": 10.5},
                                ],
                                "session": [
                                    "london",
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
                                        "2025-01-01 10:01:00",
                                    ]
                                ),
                                "outcome_value": [
                                    -0.5,
                                    0.25,
                                ],
                                "outcome_metadata": [
                                    {"atr": 11.0},
                                    {"atr": 12.0},
                                ],
                                "session": [
                                    "london",
                                    "london",
                                ],
                            }
                        ),
                    ),
                ]
            )


    original = StatisticalValidationPipelineRunner().run(
        ranking,
        Repository(),
    )

    from src.research.statistics.validation.walk_forward_outcome_cache import (
        WalkForwardOutcomeCacheBuilder,
    )
    from src.research.statistics.validation.cached_candidate_validation_runner import (
        CachedCandidateValidationRunner,
    )

    cached = StatisticalValidationPipelineRunner(
        outcome_cache_builder=WalkForwardOutcomeCacheBuilder(),
        cached_validation_runner=CachedCandidateValidationRunner(),
    ).run(
        ranking,
        Repository(),
    )

    assert original[
        [
            "candidate",
            "sample_size",
            "mean_return",
            "p_value",
        ]
    ].equals(
        cached[
            [
                "candidate",
                "sample_size",
                "mean_return",
                "p_value",
            ]
        ]
    )
