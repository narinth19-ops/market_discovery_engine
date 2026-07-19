from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class BaselineMarginalAttributionReport:
    frame: pd.DataFrame | None = None

    def to_frame(self) -> pd.DataFrame:
        return self.frame.copy()

    def build(
        self,
        properties: pd.DataFrame,
        attribution: pd.DataFrame,
    ) -> "BaselineMarginalAttributionReport":
        rows = []

        property_map = {}

        for _, row in properties.iterrows():
            definition = str(
                row["market_state_definition"]
            )

            property_map[row["property_id"]] = {
                "definition": definition,
                "evidence_level": row.get(
                    "evidence_level",
                    "",
                ),
            }

        for _, prop in properties.iterrows():
            property_id = prop["property_id"]

            current = attribution[
                attribution["property_id"] == property_id
            ]

            if current.empty:
                rows.append(
                    {
                        "property_id": property_id,
                        "parent_property_id": None,
                        "classification": "UNRESOLVED",
                    }
                )
                continue

            definition = str(
                prop["market_state_definition"]
            )

            parent_id = None
            parent_definition_length = 0

            definition_parts = {
                part.strip()
                for part in definition.split("+")
            }

            for candidate_id, candidate in property_map.items():
                if candidate_id == property_id:
                    continue

                candidate_parts = {
                    part.strip()
                    for part in candidate["definition"].split("+")
                }

                if (
                    candidate_parts < definition_parts
                    and len(candidate_parts)
                    > parent_definition_length
                ):
                    parent_id = candidate_id
                    parent_definition_length = len(
                        candidate_parts
                    )

            child_row = current.iloc[0]

            parent_mean_r = None
            parent_pf = None
            parent_samples = None

            if parent_id is not None:
                parent = attribution[
                    attribution["property_id"]
                    == parent_id
                ]

                if not parent.empty:
                    parent_row = parent.iloc[0]

                    parent_mean_r = (
                        parent_row["mean_forward_r"]
                    )
                    parent_pf = (
                        parent_row["mean_profit_factor"]
                    )
                    parent_samples = (
                        parent_row[
                            "total_forward_samples"
                        ]
                    )

            delta_r = None
            delta_pf = None

            if parent_mean_r is not None:
                delta_r = (
                    child_row["mean_forward_r"]
                    - parent_mean_r
                )

                delta_pf = (
                    child_row["mean_profit_factor"]
                    - parent_pf
                )

            if parent_id is None:
                classification = "BASE"

            elif delta_r > 0:
                classification = "INCREMENT"

            else:
                classification = "REDUNDANT"

            rows.append(
                {
                    "property_id": property_id,
                    "parent_property_id": parent_id,
                    "classification": classification,
                    "child_mean_forward_r": (
                        child_row["mean_forward_r"]
                    ),
                    "parent_mean_forward_r": parent_mean_r,
                    "delta_forward_r": delta_r,
                    "child_profit_factor": (
                        child_row["mean_profit_factor"]
                    ),
                    "parent_profit_factor": parent_pf,
                    "delta_profit_factor": delta_pf,
                    "child_samples": (
                        child_row[
                            "total_forward_samples"
                        ]
                    ),
                    "parent_samples": parent_samples,
                }
            )

        return BaselineMarginalAttributionReport(
            pd.DataFrame(rows)
        )
