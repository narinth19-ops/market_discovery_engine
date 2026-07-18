from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class StatisticalValidationReadinessResult:
    missing_columns: tuple[str, ...]
    edge_test_available: bool
    effect_size_available: bool
    statistical_power_available: bool
    fdr_available: bool

    @property
    def passed(self) -> bool:
        return (
            not self.missing_columns
            and self.edge_test_available
            and self.effect_size_available
            and self.statistical_power_available
            and self.fdr_available
        )


class StatisticalValidationReadinessCheck:
    REQUIRED_COLUMNS = (
        "candidate",
        "mean_r",
        "p_value",
    )

    def validate(
        self,
        *,
        available_columns: set[str],
        edge_test_class: Any,
        effect_size_class: Any,
        statistical_power_class: Any,
        fdr_class: Any,
    ) -> StatisticalValidationReadinessResult:
        missing_columns = tuple(
            column
            for column in self.REQUIRED_COLUMNS
            if column not in available_columns
        )

        return StatisticalValidationReadinessResult(
            missing_columns=missing_columns,
            edge_test_available=edge_test_class is not None,
            effect_size_available=effect_size_class is not None,
            statistical_power_available=(
                statistical_power_class is not None
            ),
            fdr_available=fdr_class is not None,
        )
