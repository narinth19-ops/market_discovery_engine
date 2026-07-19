from __future__ import annotations

import pandas as pd


class EdgeStabilityValidator:

    REQUIRED_COLUMNS = {
        "candidate",
        "test_year",
        "mean_r",
        "count",
    }

    def validate(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:

        self._validate_columns(df)

        if df.empty:
            return pd.DataFrame(
                columns=[
                    "candidate",
                    "years_tested",
                    "survived_years",
                    "failed_years",
                    "survival_ratio",
                    "median_effect",
                    "effect_std",
                    "sample_size_median",
                    "sample_size_std",
                    "stability_score",
                ]
            )

        rows = []

        for candidate, group in df.groupby(
            "candidate"
        ):
            effects = group["mean_r"]

            years_tested = len(group)

            survived_years = int(
                (effects > 0).sum()
            )

            failed_years = (
                years_tested
                - survived_years
            )

            survival_ratio = (
                survived_years
                / years_tested
            )

            effect_std = float(
                effects.std(
                    ddof=0
                )
            )

            stability_score = (
                survival_ratio
                / (1.0 + effect_std)
            )

            rows.append(
                {
                    "candidate": candidate,
                    "years_tested": years_tested,
                    "survived_years": survived_years,
                    "failed_years": failed_years,
                    "survival_ratio": survival_ratio,
                    "median_effect": float(
                        effects.median()
                    ),
                    "effect_std": effect_std,
                    "sample_size_median": float(
                        group["count"].median()
                    ),
                    "sample_size_std": float(
                        group["count"].std(
                            ddof=0
                        )
                    ),
                    "stability_score": stability_score,
                }
            )

        return pd.DataFrame(rows)

    def _validate_columns(
        self,
        df: pd.DataFrame,
    ) -> None:

        missing = (
            self.REQUIRED_COLUMNS
            - set(df.columns)
        )

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )
