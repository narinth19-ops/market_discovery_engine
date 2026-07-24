from __future__ import annotations

import pandas as pd


class CanonicalPropertyAttribution:
    OUTPUT_COLUMNS = [
        "property",
        "property_value",
        "canonical_role",
        "evidence_score",
        "reason",
    ]

    def build(
        self,
        *,
        feature_contribution: pd.DataFrame,
        ablation: pd.DataFrame,
        interaction: pd.DataFrame | None = None,
        triple_interaction: pd.DataFrame | None = None,
    ) -> pd.DataFrame:

        frame = feature_contribution.copy()

        frame = frame.merge(
            ablation[
                [
                    "removed_feature",
                    "contribution_rank",
                    "contribution_score",
                ]
            ],
            left_on=(
                frame["feature_family"]
                + "="
                + frame["feature_value"]
            ),
            right_on="removed_feature",
            how="left",
        )

        frame["interaction_strength"] = (
            self._build_interaction_strength(
                frame,
                interaction,
                triple_interaction,
            )
        )

        frame["evidence_score"] = (
            frame.apply(
                self._calculate_evidence_score,
                axis=1,
            )
        )

        frame["canonical_role"] = (
            frame.apply(
                self._assign_role,
                axis=1,
            )
        )

        frame["reason"] = (
            frame.apply(
                self._build_reason,
                axis=1,
            )
        )

        result = frame.rename(
            columns={
                "feature_family": "property",
                "feature_value": "property_value",
            }
        )

        return result[
            self.OUTPUT_COLUMNS
        ]

    @staticmethod
    def _build_interaction_strength(
        frame: pd.DataFrame,
        interaction: pd.DataFrame | None,
        triple_interaction: pd.DataFrame | None = None,
    ) -> pd.Series:
        values = []

        for _, row in frame.iterrows():
            token = (
                str(row["feature_family"])
                + "="
                + str(row["feature_value"])
            )

            strengths = []

            for source in (
                interaction,
                triple_interaction,
            ):
                if source is None:
                    continue

                mask = (
                    (source["feature_a"] == token)
                    |
                    (source["feature_b"] == token)
                    |
                    (
                        source.get(
                            "feature_c",
                            pd.Series(
                                "",
                                index=source.index,
                            ),
                        )
                        == token
                    )
                )

                if mask.any():
                    strengths.append(
                        float(
                            source.loc[
                                mask,
                                "significant_ratio",
                            ].max()
                        )
                    )

            values.append(
                max(strengths)
                if strengths
                else 0.0
            )

        return pd.Series(
            values,
            index=frame.index,
        )


    @staticmethod
    def _calculate_evidence_score(
        row: pd.Series,
    ) -> float:
        contribution = row.get(
            "contribution_score",
            0.0,
        )

        if pd.isna(contribution):
            contribution = 0.0

        return (
            abs(float(contribution))
            +
            float(
                row.get(
                    "mean_stability_score",
                    0.0,
                )
            )
            +
            abs(
                float(
                    row.get(
                        "mean_r",
                        0.0,
                    )
                )
            )
        )

    @staticmethod
    def _build_reason(
        row: pd.Series,
    ) -> str:
        role = row["canonical_role"]

        reasons = {
            "PRIMARY_EDGE":
                "highest ablation contribution",
            "AMPLIFIER":
                "interaction-supported volatility amplification",
            "LOCATION_FILTER":
                "location dependency evidence",
            "CONTEXT":
                "secondary contextual condition",
        }

        return reasons[role]

    @staticmethod
    def _assign_role(
        row: pd.Series,
    ) -> str:

        if (
            pd.notna(
                row.get("contribution_rank")
            )
            and int(
                row["contribution_rank"]
            ) == 1
        ):
            return "PRIMARY_EDGE"

        property_name = str(
            row.get(
                "feature_family",
                "",
            )
        )

        if property_name in {
            "pdh_distance_bucket",
            "pdl_distance_bucket",
        }:
            return "LOCATION_FILTER"

        if (
            property_name
            == "parkinson_volatility_regime"
            and
            float(
                row.get(
                    "interaction_strength",
                    0.0,
                )
            )
            >= 0.75
        ):
            return "AMPLIFIER"

        return "CONTEXT"
