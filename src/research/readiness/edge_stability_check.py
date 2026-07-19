from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EdgeStabilityReadinessResult:

    validator_available: bool
    report_available: bool

    @property
    def passed(self) -> bool:
        return (
            self.validator_available
            and self.report_available
        )


class EdgeStabilityReadinessCheck:

    def validate(
        self,
        *,
        validator_class,
        report_class,
    ) -> EdgeStabilityReadinessResult:

        return EdgeStabilityReadinessResult(
            validator_available=(
                validator_class is not None
            ),
            report_available=(
                report_class is not None
            ),
        )
