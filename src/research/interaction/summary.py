from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class InteractionSummary:
    depth: int = 2

    REQUIRED_COLUMNS = {
        "candidate",
        "count",
        "profit_factor",
        "mean_r",
    }

    OUTPUT_COLUMNS = [
        "interaction",
        "feature_a",
        "value_a",
        "feature_b",
        "value_b",
        "candidate_count",
        "total_observations",
        "valid_profit_factor_count",
        "valid_mean_r_count",
        "avg_profit_factor",
        "avg_mean_r",
        "best_profit_factor",
        "best_mean_r",
    ]

    def build(self, results: pd.DataFrame) -> pd.DataFrame:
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

            tokens = candidate.split("__")

            if len(tokens) != self.depth:
                continue

            conditions = []

            for token in tokens:
                if "=" not in token:
                    conditions = []
                    break

                feature, value = token.split("=", 1)
                conditions.append((feature, value))

            if len(conditions) != 2:
                continue

            feature_a, value_a = conditions[0]
            feature_b, value_b = conditions[1]

            rows.append(
                {
                    "interaction": candidate,
                    "feature_a": feature_a,
                    "value_a": value_a,
                    "feature_b": feature_b,
                    "value_b": value_b,
                    "observations": row["count"],
                    "profit_factor": row["profit_factor"],
                    "mean_r": row["mean_r"],
                }
            )

        if not rows:
            return pd.DataFrame(columns=self.OUTPUT_COLUMNS)

        frame = pd.DataFrame(rows)

        summary = (
            frame.groupby(
                [
                    "interaction",
                    "feature_a",
                    "value_a",
                    "feature_b",
                    "value_b",
                ],
                as_index=False,
            )
            .agg(
                candidate_count=("interaction", "size"),
                total_observations=("observations", "sum"),
                valid_profit_factor_count=("profit_factor", "count"),
                valid_mean_r_count=("mean_r", "count"),
                avg_profit_factor=("profit_factor", "mean"),
                avg_mean_r=("mean_r", "mean"),
                best_profit_factor=("profit_factor", "max"),
                best_mean_r=("mean_r", "max"),
            )
            .sort_values(
                [
                    "avg_profit_factor",
                    "avg_mean_r",
                    "total_observations",
                ],
                ascending=[False, False, False],
                na_position="last",
            )
            .reset_index(drop=True)
        )

        return summary[self.OUTPUT_COLUMNS]
