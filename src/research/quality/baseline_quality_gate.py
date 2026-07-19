from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BaselineQualityResult:
    passed: bool
    failed_checks: tuple[str, ...]


class BaselineQualityGate:

    def validate(
        self,
        *,
        validated_edge_count: int,
        market_property_count: int,
        stability_available: bool,
        readiness_passed: bool,
    ) -> BaselineQualityResult:

        failed_checks: list[str] = []

        if validated_edge_count <= 0:
            failed_checks.append(
                "validated_edge_count"
            )

        if market_property_count <= 0:
            failed_checks.append(
                "market_property_count"
            )

        if not stability_available:
            failed_checks.append(
                "stability_available"
            )

        if not readiness_passed:
            failed_checks.append(
                "readiness_passed"
            )

        return BaselineQualityResult(
            passed=not failed_checks,
            failed_checks=tuple(
                failed_checks
            ),
        )
