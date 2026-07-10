from __future__ import annotations

import pandas as pd


class CandidateFeatureSummary:
    REQUIRED_COLUMNS = {
        "candidate",
        "profit_factor",
        "mean_r",
    }

    def build(
        self,
        results: pd.DataFrame,
    ) -> pd.DataFrame:
        missing = self.REQUIRED_COLUMNS - set(results.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        rows: list[dict[str, object]] = []

        for _, row in results.iterrows():
            candidate = row["candidate"]

            if not isinstance(candidate, str):
                continue

            for token in candidate.split("__"):
                if "=" not in token:
                    continue

                feature, value = token.split("=", 1)

                rows.append(
                    {
                        "feature": feature,
                        "value": value,
                        "profit_factor": row["profit_factor"],
                        "mean_r": row["mean_r"],
                    }
                )

        if not rows:
            return pd.DataFrame(
                columns=[
                    "feature",
                    "value",
                    "count",
                    "valid_profit_factor_count",
                    "valid_mean_r_count",
                    "avg_profit_factor",
                    "avg_mean_r",
                ]
            )

        frame = pd.DataFrame(rows)

        summary = (
            frame.groupby(
                ["feature", "value"],
                as_index=False,
            )
            .agg(
                count=("feature", "size"),
                valid_profit_factor_count=(
                    "profit_factor",
                    "count",
                ),
                valid_mean_r_count=(
                    "mean_r",
                    "count",
                ),
                avg_profit_factor=(
                    "profit_factor",
                    "mean",
                ),
                avg_mean_r=(
                    "mean_r",
                    "mean",
                ),
            )
            .sort_values(
                [
                    "feature",
                    "avg_profit_factor",
                    "avg_mean_r",
                ],
                ascending=[True, False, False],
                na_position="last",
            )
            .reset_index(drop=True)
        )

        return summary
