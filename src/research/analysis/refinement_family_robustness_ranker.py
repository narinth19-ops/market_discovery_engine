from __future__ import annotations

import numpy as np
import pandas as pd


class RefinementFamilyRobustnessRanker:
    REQUIRED_COLUMNS = {
        "family_id",
        "added_dimension",
        "added_value",
        "mean_yearly_r",
        "positive_year_ratio",
        "worst_year_r",
        "mean_profit_factor",
        "mean_trades_per_year",
    }

    OUTPUT_COLUMNS = [
        "family_rank",
        "family_id",
        "added_dimension",
        "added_value",
        "family_score",
        "mean_yearly_r",
        "positive_year_ratio",
        "worst_year_r",
        "mean_profit_factor",
        "mean_trades_per_year",
    ]

    def rank(
        self,
        source: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(source)

        frame = source.copy()

        frame["drawdown_penalty"] = (
            1.0
            /
            (
                1.0
                +
                frame["worst_year_r"]
                .abs()
            )
        )

        frame["sample_factor"] = np.log1p(
            frame["mean_trades_per_year"]
        )

        frame["family_score"] = (
            frame["mean_yearly_r"]
            *
            frame["positive_year_ratio"]
            *
            frame["drawdown_penalty"]
            *
            frame["sample_factor"]
            *
            frame["mean_profit_factor"]
        )

        frame = (
            frame.sort_values(
                by=[
                    "family_score",
                    "family_id",
                ],
                ascending=[
                    False,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

        frame.insert(
            0,
            "family_rank",
            range(
                1,
                len(frame) + 1,
            ),
        )

        return frame.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _validate_columns(
        frame: pd.DataFrame,
    ) -> None:
        missing = (
            RefinementFamilyRobustnessRanker.REQUIRED_COLUMNS
            -
            set(frame.columns)
        )

        if missing:
            raise ValueError(
                "missing required columns: "
                f"{sorted(missing)}"
            )
