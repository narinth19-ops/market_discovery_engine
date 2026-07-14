from __future__ import annotations

from dataclasses import dataclass

import pytest

from src.research.statistics.validation.method_pipeline import (
    NamedStatisticalMethod,
    StatisticalMethodPipeline,
)


@dataclass
class StubCalculator:
    result: float

    def calculate(
        self,
        outcomes: list[float],
    ) -> float:
        return self.result


@dataclass
class StubMultiMetricMethod:
    result: dict[str, float]

    def run(
        self,
        outcomes: list[float],
    ) -> dict[str, float]:
        return self.result


def test_named_method_adapts_calculator_result_to_named_metric() -> None:
    method = NamedStatisticalMethod(
        metric_name="p_value",
        calculator=StubCalculator(
            result=0.04,
        ),
    )

    result = method.run(
        [
            1.0,
            -1.0,
            0.5,
        ]
    )

    assert result == {
        "p_value": 0.04,
    }


def test_pipeline_combines_metrics_from_multiple_methods() -> None:
    pipeline = StatisticalMethodPipeline(
        methods=(
            NamedStatisticalMethod(
                metric_name="p_value",
                calculator=StubCalculator(
                    result=0.04,
                ),
            ),
            NamedStatisticalMethod(
                metric_name="effect_size",
                calculator=StubCalculator(
                    result=0.35,
                ),
            ),
        )
    )

    result = pipeline.run(
        [
            1.0,
            -1.0,
            0.5,
        ]
    )

    assert result == {
        "p_value": 0.04,
        "effect_size": 0.35,
    }


def test_pipeline_supports_method_returning_multiple_metrics() -> None:
    pipeline = StatisticalMethodPipeline(
        methods=(
            StubMultiMetricMethod(
                result={
                    "bootstrap_lower": -0.1,
                    "bootstrap_upper": 0.2,
                }
            ),
        )
    )

    result = pipeline.run(
        [
            1.0,
            -1.0,
            0.5,
        ]
    )

    assert result == {
        "bootstrap_lower": -0.1,
        "bootstrap_upper": 0.2,
    }


def test_pipeline_passes_same_outcomes_to_every_method() -> None:
    outcomes = [
        1.0,
        2.0,
        3.0,
    ]

    received_outcomes: list[list[float]] = []

    class RecordingMethod:
        def run(
            self,
            method_outcomes: list[float],
        ) -> dict[str, float]:
            received_outcomes.append(method_outcomes)
            return {}

    pipeline = StatisticalMethodPipeline(
        methods=(
            RecordingMethod(),
            RecordingMethod(),
        )
    )

    pipeline.run(outcomes)

    assert received_outcomes == [
        outcomes,
        outcomes,
    ]


def test_pipeline_rejects_duplicate_metric_names() -> None:
    pipeline = StatisticalMethodPipeline(
        methods=(
            StubMultiMetricMethod(
                result={
                    "p_value": 0.04,
                }
            ),
            StubMultiMetricMethod(
                result={
                    "p_value": 0.07,
                }
            ),
        )
    )

    with pytest.raises(
        ValueError,
        match="duplicate statistical metric: p_value",
    ):
        pipeline.run(
            [
                1.0,
                -1.0,
            ]
        )


def test_empty_pipeline_returns_empty_metrics() -> None:
    pipeline = StatisticalMethodPipeline(
        methods=()
    )

    assert pipeline.run(
        [
            1.0,
            -1.0,
        ]
    ) == {}


def test_named_method_is_stateless_after_running() -> None:
    method = NamedStatisticalMethod(
        metric_name="p_value",
        calculator=StubCalculator(
            result=0.04,
        ),
    )

    state_before = vars(method).copy()

    method.run(
        [
            1.0,
            -1.0,
        ]
    )

    assert vars(method) == state_before


def test_pipeline_is_stateless_after_running() -> None:
    pipeline = StatisticalMethodPipeline(
        methods=(
            StubMultiMetricMethod(
                result={
                    "p_value": 0.04,
                }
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
