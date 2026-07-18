from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class WalkForwardReadinessResult:
    required_columns: tuple[str, ...]
    missing_columns: tuple[str, ...]
    walk_forward_available: bool
    quantile_state_available: bool

    @property
    def passed(self) -> bool:
        return (
            not self.missing_columns
            and self.walk_forward_available
            and self.quantile_state_available
        )


class WalkForwardReadinessCheck:
    REQUIRED_COLUMNS = (
        "timestamp",
        "outcome_value",
        "atr",
    )

    def validate(
        self,
        *,
        available_columns: Iterable[str],
        walk_forward_class,
        quantile_state_class,
    ) -> WalkForwardReadinessResult:
        available = set(
            available_columns
        )

        missing_columns = tuple(
            column
            for column in self.REQUIRED_COLUMNS
            if column not in available
        )

        return WalkForwardReadinessResult(
            required_columns=self.REQUIRED_COLUMNS,
            missing_columns=missing_columns,
            walk_forward_available=(
                walk_forward_class is not None
            ),
            quantile_state_available=(
                quantile_state_class is not None
            ),
        )
