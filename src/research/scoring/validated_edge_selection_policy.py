from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ValidatedEdgeSelectionPolicy:
    minimum_historical_years: int = 10
    minimum_historical_positive_ratio: float = 0.80
    minimum_historical_sample_size: int = 10_000

    maximum_adjusted_p_value: float = 0.05
    minimum_effect_size: float = 0.0

    minimum_forward_sample_size: int = 1_000
    minimum_forward_mean_r: float = 0.0
    minimum_forward_profit_factor: float = 1.0

    minimum_positive_fold_ratio: float = 0.80
    minimum_stability_score: float = 0.75

    minimum_survival_years: int = 11
    minimum_survival_mean_r: float = 0.0
    minimum_survival_avg_profit_factor: float = 1.0

    REQUIRED_COLUMNS = (
        "candidate",
        "historical_years",
        "historical_positive_ratio",
        "historical_sample_size",
        "effect_size",
        "adjusted_p_value",
        "forward_sample_size",
        "forward_mean_r",
        "forward_profit_factor",
        "positive_fold_ratio",
        "stability_score",
        "survival_years",
        "survival_mean_r",
        "survival_avg_profit_factor",
    )


    def evaluate(
        self,
        candidates: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            candidates
        )

        report = candidates.copy()

        rule_results = {
            "historical_years": report[
                "historical_years"
            ].ge(
                self.minimum_historical_years
            ),
            "historical_positive_ratio": report[
                "historical_positive_ratio"
            ].ge(
                self.minimum_historical_positive_ratio
            ),
            "historical_sample_size": report[
                "historical_sample_size"
            ].ge(
                self.minimum_historical_sample_size
            ),
            "effect_size": report[
                "effect_size"
            ].gt(
                self.minimum_effect_size
            ),
            "adjusted_p_value": report[
                "adjusted_p_value"
            ].le(
                self.maximum_adjusted_p_value
            ),
            "forward_sample_size": report[
                "forward_sample_size"
            ].ge(
                self.minimum_forward_sample_size
            ),
            "forward_mean_r": report[
                "forward_mean_r"
            ].gt(
                self.minimum_forward_mean_r
            ),
            "forward_profit_factor": report[
                "forward_profit_factor"
            ].gt(
                self.minimum_forward_profit_factor
            ),
            "positive_fold_ratio": report[
                "positive_fold_ratio"
            ].ge(
                self.minimum_positive_fold_ratio
            ),
            "stability_score": report[
                "stability_score"
            ].ge(
                self.minimum_stability_score
            ),
            "survival_years": report[
                "survival_years"
            ].ge(
                self.minimum_survival_years
            ),
            "survival_mean_r": report[
                "survival_mean_r"
            ].gt(
                self.minimum_survival_mean_r
            ),
            "survival_avg_profit_factor": report[
                "survival_avg_profit_factor"
            ].gt(
                self.minimum_survival_avg_profit_factor
            ),
        }

        passed = pd.DataFrame(
            rule_results,
            index=report.index,
        ).fillna(
            False
        )

        report["selected"] = passed.all(
            axis=1
        )

        report["failed_rules"] = passed.apply(
            lambda row: ";".join(
                rule
                for rule, rule_passed in row.items()
                if not rule_passed
            ),
            axis=1,
        )

        return report

    def select(
        self,
        candidates: pd.DataFrame,
    ) -> pd.DataFrame:
        report = self.evaluate(
            candidates
        )

        return (
            report.loc[
                report["selected"],
                list(candidates.columns),
            ]
            .reset_index(
                drop=True
            )
        )

    def _validate_columns(
        self,
        candidates: pd.DataFrame,
    ) -> None:
        missing = sorted(
            set(
                self.REQUIRED_COLUMNS
            )
            - set(
                candidates.columns
            )
        )

        if missing:
            raise ValueError(
                "Missing required selection columns: "
                + ", ".join(
                    missing
                )
            )
