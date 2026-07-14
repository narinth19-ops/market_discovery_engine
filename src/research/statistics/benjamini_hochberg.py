from __future__ import annotations

import numpy as np
import pandas as pd


class BenjaminiHochbergCorrection:
    def correct(
        self,
        results: pd.DataFrame,
        *,
        p_value_column: str = "p_value",
        alpha: float = 0.05,
    ) -> pd.DataFrame:
        if alpha <= 0 or alpha >= 1:
            raise ValueError(
                "alpha must be between 0 and 1"
            )

        if p_value_column not in results.columns:
            raise ValueError(
                f"Missing column: {p_value_column}"
            )

        if results.empty:
            output = results.copy()
            output["fdr_rank"] = pd.Series(dtype=int)
            output["fdr_threshold"] = pd.Series(dtype=float)
            output["adjusted_p_value"] = pd.Series(dtype=float)
            output["is_significant"] = pd.Series(dtype=bool)
            return output

        p_values = results[p_value_column]

        if p_values.isna().any():
            raise ValueError(
                "p_value contains NaN"
            )

        if (
            (p_values < 0).any()
            or (p_values > 1).any()
        ):
            raise ValueError(
                "p_value must be between 0 and 1"
            )

        output = results.copy()

        sorted_index = (
            p_values
            .sort_values()
            .index
        )

        sorted_p = (
            p_values
            .loc[sorted_index]
            .to_numpy()
        )

        n_tests = len(sorted_p)

        ranks = np.arange(
            1,
            n_tests + 1,
        )

        thresholds = (
            ranks / n_tests
        ) * alpha

        adjusted = (
            sorted_p
            * n_tests
            / ranks
        )

        adjusted = np.minimum.accumulate(
            adjusted[::-1]
        )[::-1]

        adjusted = np.minimum(
            adjusted,
            1.0,
        )

        significant_ranks = np.where(
            sorted_p <= thresholds
        )[0]

        cutoff = (
            significant_ranks.max() + 1
            if len(significant_ranks) > 0
            else 0
        )

        significant_sorted = (
            ranks <= cutoff
        )

        ranked = pd.DataFrame(
            {
                "fdr_rank": ranks,
                "fdr_threshold": thresholds,
                "adjusted_p_value": adjusted,
                "is_significant": significant_sorted,
            },
            index=sorted_index,
        )

        return output.join(ranked)
