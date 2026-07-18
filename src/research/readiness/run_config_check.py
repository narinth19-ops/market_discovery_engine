from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RunConfigReadinessResult:
    has_dimensions: bool
    has_max_depth: bool
    has_partial_forward_years: bool

    @property
    def passed(self) -> bool:
        return (
            self.has_dimensions
            and self.has_max_depth
            and self.has_partial_forward_years
        )


class RunConfigReadinessCheck:
    def __init__(
        self,
        *,
        dimensions: dict,
        max_depth: int | None,
        partial_forward_years: set[int],
    ) -> None:
        self._dimensions = dimensions
        self._max_depth = max_depth
        self._partial_forward_years = partial_forward_years

    def validate(self) -> RunConfigReadinessResult:
        return RunConfigReadinessResult(
            has_dimensions=bool(
                self._dimensions
            ),
            has_max_depth=(
                self._max_depth is not None
            ),
            has_partial_forward_years=bool(
                self._partial_forward_years
            ),
        )

    def run(self) -> RunConfigReadinessResult:
        return self.validate()
