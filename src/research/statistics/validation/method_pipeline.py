from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol


class StatisticalCalculator(Protocol):
    def calculate(
        self,
        outcomes: list[float],
    ) -> float:
        ...


class StatisticalMethod(Protocol):
    def run(
        self,
        outcomes: list[float],
    ) -> dict[str, float]:
        ...


class NamedStatisticalMethod:
    def __init__(
        self,
        metric_name: str,
        calculator: StatisticalCalculator,
    ) -> None:
        self._metric_name = metric_name
        self._calculator = calculator

    def run(
        self,
        outcomes: list[float],
    ) -> dict[str, float]:
        return {
            self._metric_name: self._calculator.calculate(
                outcomes
            )
        }


class StatisticalMethodPipeline:
    def __init__(
        self,
        methods: Iterable[StatisticalMethod],
    ) -> None:
        self._methods = tuple(methods)

    def run(
        self,
        outcomes: list[float],
    ) -> dict[str, float]:
        combined_metrics: dict[str, float] = {}

        for method in self._methods:
            method_metrics = method.run(outcomes)

            for metric_name, metric_value in method_metrics.items():
                if metric_name in combined_metrics:
                    raise ValueError(
                        "duplicate statistical metric: "
                        f"{metric_name}"
                    )

                combined_metrics[metric_name] = metric_value

        return combined_metrics
