from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.robustness.result import (
    RobustnessResult,
)


@dataclass(frozen=True)
class RobustnessValidator:
    minimum_years: int = 3
    minimum_survival_rate: float = 0.5

    REQUIRED_COLUMNS = {
        "candidate",
        "years",
    }

    def __post_init__(self) -> None:
        if self.minimum_years <= 0:
            raise ValueError(
                "minimum_years must be greater than zero"
            )

        if (
            self.minimum_survival_rate < 0
            or self.minimum_survival_rate > 1
        ):
            raise ValueError(
                "minimum_survival_rate must be between 0 and 1"
            )

    def validate(
        self,
        summary: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            summary
        )

        self._validate_values(
            summary
        )

        if summary.empty:
            output = summary.copy()
            output["survival_rate"] = pd.Series(
                dtype=float
            )
            output["is_robust"] = pd.Series(
                dtype=bool
            )
            output["robustness_reason"] = pd.Series(
                dtype=str
            )
            return output

        output = summary.copy()

        output["survival_rate"] = 1.0

        output["is_robust"] = (
            output["years"]
            >= self.minimum_years
        ) & (
            output["survival_rate"]
            >= self.minimum_survival_rate
        )

        output["robustness_reason"] = (
            output["is_robust"]
            .map(
                {
                    True: "passed",
                    False: "failed",
                }
            )
        )

        return output

    def _validate_values(
        self,
        summary: pd.DataFrame,
    ) -> None:
        if (
            summary["years"] < 0
        ).any():
            raise ValueError(
                "years cannot be negative"
            )


    def validate_candidate(
        self,
        row: pd.Series,
    ) -> RobustnessResult:
        years_tested = int(row["years"])

        survival_rate = 1.0

        return RobustnessResult(
            candidate=str(row["candidate"]),
            years_tested=years_tested,
            survival_rate=survival_rate,
            performance_std=float(
                row.get(
                    "mean_r_std",
                    0.0,
                )
            ),
            robustness_score=float(
                row.get(
                    "robustness_score",
                    0.0,
                )
            ),
        )


    def _validate_columns(
        self,
        summary: pd.DataFrame,
    ) -> None:
        missing = (
            self.REQUIRED_COLUMNS
            - set(summary.columns)
        )

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )
