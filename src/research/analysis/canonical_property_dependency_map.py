from __future__ import annotations

import pandas as pd


class CanonicalPropertyDependencyMap:
    OUTPUT_COLUMNS = [
        "property_a",
        "property_value_a",
        "property_b",
        "property_value_b",
        "relationship",
        "interaction_ratio",
        "mean_robustness",
        "reason",
    ]

    def build(
        self,
        *,
        attribution: pd.DataFrame,
        interaction: pd.DataFrame,
    ) -> pd.DataFrame:

        role_map = {}

        for _, row in attribution.iterrows():
            role_map[
                f"{row['property']}={row['property_value']}"
            ] = row["canonical_role"]

        records = []

        for _, row in interaction.iterrows():
            feature_a = row["feature_a"]
            feature_b = row["feature_b"]

            role_a = role_map.get(feature_a)
            role_b = role_map.get(feature_b)

            if {
                role_a,
                role_b,
            } == {
                "PRIMARY_EDGE",
                "AMPLIFIER",
            }:
                relationship = "STRUCTURAL_COMBINATION"
                reason = (
                    "primary edge combined with amplifier property"
                )

            elif (
                role_a == "AMPLIFIER"
                or role_b == "AMPLIFIER"
            ):
                relationship = "AMPLIFIER"
                reason = (
                    "amplifier-supported interaction evidence"
                )

            elif {
                feature_a.split("=")[0],
                feature_b.split("=")[0],
            } == {
                "pdh_distance_bucket",
                "pdl_distance_bucket",
            }:
                relationship = "LOCATION_PAIR"
                reason = (
                    "location dependency evidence"
                )

            else:
                continue

            property_a, value_a = feature_a.split(
                "=",
                maxsplit=1,
            )

            property_b, value_b = feature_b.split(
                "=",
                maxsplit=1,
            )

            records.append(
                {
                    "property_a": property_a,
                    "property_value_a": value_a,
                    "property_b": property_b,
                    "property_value_b": value_b,
                    "relationship": relationship,
                    "interaction_ratio": (
                        row["significant_ratio"]
                    ),
                    "mean_robustness": (
                        row["mean_robustness"]
                    ),
                    "reason": reason,
                }
            )

        if not records:
            return pd.DataFrame(
                columns=self.OUTPUT_COLUMNS
            )

        return pd.DataFrame(
            records
        )[self.OUTPUT_COLUMNS]
