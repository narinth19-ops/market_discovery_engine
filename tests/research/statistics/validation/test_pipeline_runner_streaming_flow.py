from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.pipeline_runner import (
    StatisticalValidationPipelineRunner,
)


class FakeRepository:
    def iter_years(self):
        return iter([])


class FakeStreamingValidator:
    def __init__(self):
        self.called = False

    def validate(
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
                "sample_size": [
                    2,
                ],
                "mean_return": [
                    0.25,
                ],
                "effect_size": [
                    0.5,
                ],
                "statistical_power": [
                    0.8,
                ],
                "p_value": [
                    0.05,
                ],
            }
        )


def test_pipeline_runner_can_use_streaming_validation():
    validator = FakeStreamingValidator()

    runner = StatisticalValidationPipelineRunner(
        streaming_validation_runner=validator,
    )

    result = runner.run(
        pd.DataFrame(
            {
                "candidate": [
                    "session=london",
                ],
            }
        ),
        repository=FakeRepository(),
    )

    assert validator.called is True

    assert (
        result.iloc[0]["candidate"]
        == "session=london"
    )
