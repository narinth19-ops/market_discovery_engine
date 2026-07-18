from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DiscoveryReadinessReport:
    checks: tuple[object, ...]

    @property
    def is_ready(self) -> bool:
        return all(
            getattr(
                check,
                "passed",
                False,
            )
            for check in self.checks
        )
