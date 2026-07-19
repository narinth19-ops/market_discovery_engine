from __future__ import annotations

import pandas as pd


class BaselineAttributionReport:
    def build(
        self,
        validated_edges: pd.DataFrame,
        properties: pd.DataFrame,
    ) -> pd.DataFrame:
        rows = []

        for _, prop in properties.iterrows():
            definition = str(prop["market_state_definition"])

            definition_parts = [
                part.strip()
                for part in definition.split("+")
            ]

            matched = []

            for _, edge in validated_edges.iterrows():
                candidate = str(edge["candidate"])

                if all(
                    part in candidate
                    for part in definition_parts
                ):
                    matched.append(edge)

            if not matched:
                continue

            matched_df = pd.DataFrame(matched)

            rows.append(
                {
                    "property_id": prop["property_id"],
                    "property_name": prop["property_name"],
                    "edge_count": len(matched_df),
                    "validated_count": len(matched_df),
                    "coverage_ratio": (
                        len(matched_df)
                        / len(validated_edges)
                    ),
                    "mean_forward_r": (
                        matched_df["forward_mean_r"]
                        .mean()
                    ),
                    "median_forward_r": (
                        matched_df["forward_mean_r"]
                        .median()
                    ),
                    "mean_profit_factor": (
                        matched_df["forward_profit_factor"]
                        .mean()
                    ),
                    "median_profit_factor": (
                        matched_df["forward_profit_factor"]
                        .median()
                    ),
                    "total_forward_samples": (
                        matched_df["forward_sample_size"]
                        .sum()
                    ),
                }
            )

        report = pd.DataFrame(rows)

        if report.empty:
            return report

        report = report.sort_values(
            by="mean_forward_r",
            ascending=False,
        ).reset_index(drop=True)

        report["contribution_rank"] = (
            range(1, len(report) + 1)
        )

        return report
