from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol


class StatisticalMethod(Protocol):
    def calculate(
        self,
        outcomes: list[float],
    ) -> float:
        ...


class StatisticalMethodPipeline:
    def __init__(
        self,
        methods: Iterable[
            tuple[
                str,
                StatisticalMethod,
            ]
        ],
    ) -> None:
        self._methods = tuple(methods)

    def run(
        self,
        outcomes: list[float],
    ) -> dict[str, float]:
        return {
            metric_name: method.calculate(outcomes)
            for metric_name, method in self._methods
        }
