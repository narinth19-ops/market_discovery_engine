from __future__ import annotations

from dataclasses import dataclass

from src.research.statistics.validation.method_pipeline import (
    StatisticalMethodPipeline,
)


@dataclass
class StubStatisticalMethod:
    result: float

    def calculate(
        self,
        outcomes: list[float],
    ) -> float:
        return self.result


def test_pipeline_combines_named_statistical_method_results() -> None:
    outcomes = [
        1.0,
        -1.0,
        0.5,
    ]

    pipeline = StatisticalMethodPipeline(
        methods=(
            (
                "p_value",
                StubStatisticalMethod(
                    result=0.04,
                ),
            ),
            (
                "effect_size",
                StubStatisticalMethod(
                    result=0.35,
                ),
            ),
        )
    )

    result = pipeline.run(outcomes)

    assert result == {
        "p_value": 0.04,
        "effect_size": 0.35,
    }


def test_pipeline_passes_same_outcomes_to_every_method() -> None:
    outcomes = [
        1.0,
        2.0,
        3.0,
    ]

    received_outcomes: list[list[float]] = []

    class RecordingMethod:
        def calculate(
            self,
            method_outcomes: list[float],
        ) -> float:
            received_outcomes.append(method_outcomes)
            return 1.0

    pipeline = StatisticalMethodPipeline(
        methods=(
            (
                "first_metric",
                RecordingMethod(),
            ),
            (
                "second_metric",
                RecordingMethod(),
            ),
        )
    )

    pipeline.run(outcomes)

    assert received_outcomes == [
        outcomes,
        outcomes,
    ]


def test_pipeline_is_stateless_after_running() -> None:
    pipeline = StatisticalMethodPipeline(
        methods=(
            (
                "p_value",
                StubStatisticalMethod(
                    result=0.04,
                ),
            ),
        )
    )

    state_before = vars(pipeline).copy()

    pipeline.run(
        [
            1.0,
            -1.0,
        ]
    )

    assert vars(pipeline) == state_before
