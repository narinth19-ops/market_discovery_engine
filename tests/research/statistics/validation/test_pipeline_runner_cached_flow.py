from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.pipeline_runner import (
    StatisticalValidationPipelineRunner,
)


class FakeCacheBuilder:
    def __init__(self):
        self.called = False

    def build(
        self,
        candidates,
        repository,
    ):
        self.called = True

        return pd.DataFrame(
            {
                "candidate": [
                    "session=london",
                ],
                "outcome_value": [
                    1.0,
                ],
            }
        )


class FakeCachedValidator:
    def __init__(self):
        self.called = False

    def validate(
        self,
        candidate,
        outcome_cache,
    ):
        self.called = True

        return type(
            "Result",
            (),
            {
                "candidate": candidate,
                "sample_size": 1,
                "mean_return": 1.0,
                "effect_size": 1.0,
                "statistical_power": 1.0,
                "p_value": 0.01,
            },
        )()


def test_pipeline_runner_can_use_cached_validation_flow():
    runner = StatisticalValidationPipelineRunner(
        outcome_cache_builder=FakeCacheBuilder(),
        cached_validation_runner=FakeCachedValidator(),
    )

    result = runner.run(
        pd.DataFrame(
            {
                "candidate": [
                    "session=london",
                ],
            }
        ),
        repository=object(),
    )

    assert result.iloc[0]["candidate"] == (
        "session=london"
    )


class EmptyCachedValidator:
    def validate(
        self,
        candidate,
        outcome_cache,
    ):
        return None


def test_pipeline_runner_skips_candidates_without_outcomes():
    runner = StatisticalValidationPipelineRunner(
        outcome_cache_builder=FakeCacheBuilder(),
        cached_validation_runner=EmptyCachedValidator(),
    )

    result = runner.run(
        pd.DataFrame(
            {
                "candidate": [
                    "session=london",
                ],
            }
        ),
        repository=object(),
    )

    assert result.empty


class EmptyResultCachedValidator:
    def validate(
        self,
        candidate,
        outcome_cache,
    ):
        return None


def test_pipeline_runner_returns_validation_schema_when_all_candidates_skipped():
    runner = StatisticalValidationPipelineRunner(
        outcome_cache_builder=FakeCacheBuilder(),
        cached_validation_runner=EmptyResultCachedValidator(),
    )

    result = runner.run(
        pd.DataFrame(
            {
                "candidate": [
                    "session=london",
                ],
            }
        ),
        repository=object(),
    )

    assert list(result.columns) == [
        "candidate",
        "sample_size",
        "mean_return",
        "effect_size",
        "statistical_power",
        "p_value",
    ]


def test_pipeline_runner_skips_zero_variance_cached_candidate():
    from src.research.statistics.validation.cached_candidate_validation_runner import (
        CachedCandidateValidationRunner,
    )

    class FakeOutcomeCacheBuilder:
        def build(
            self,
            candidates,
            repository,
        ):
            return pd.DataFrame(
                {
                    "candidate": [
                        "session=London",
                        "session=London",
                        "session=Asia",
                        "session=Asia",
                    ],
                    "outcome_value": [
                        1.0,
                        1.0,
                        -1.0,
                        1.0,
                    ],
                }
            )

    runner = StatisticalValidationPipelineRunner(
        outcome_cache_builder=FakeOutcomeCacheBuilder(),
        cached_validation_runner=CachedCandidateValidationRunner(),
    )

    result = runner.run(
        pd.DataFrame(
            {
                "candidate": [
                    "session=London",
                    "session=Asia",
                ],
            }
        ),
        repository=None,
    )

    assert result["candidate"].tolist() == [
        "session=Asia",
    ]
