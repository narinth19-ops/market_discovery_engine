from __future__ import annotations

from collections.abc import Iterable

from src.research.readiness.report import (
    DiscoveryReadinessReport,
)


class DiscoveryReadinessRunner:
    def __init__(
        self,
        checks: Iterable[object],
    ) -> None:
        self._checks = tuple(checks)

    def run(self) -> DiscoveryReadinessReport:
        results = tuple(
            check.run()
            for check in self._checks
        )

        return DiscoveryReadinessReport(
            checks=results,
        )
