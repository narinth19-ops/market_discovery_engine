from __future__ import annotations

import pandas as pd

from src.research.robustness.edge_stability import (
    EdgeStabilityValidator,
)


class MarketPropertySurvivalAnalyzer:
    def __init__(
        self,
        stability_validator=None,
    ):
        if stability_validator is None:
            stability_validator = EdgeStabilityValidator()

        self.stability_validator = (
            stability_validator
        )

    def analyze(
        self,
        properties: pd.DataFrame,
        walk_forward: pd.DataFrame,
    ) -> pd.DataFrame:

        rows = []

        for _, prop in properties.iterrows():

            candidate = (
                prop["representative_candidate"]
            )

            candidate_history = (
                walk_forward[
                    (
                        walk_forward["candidate"]
                        == candidate
                    )
                    |
                    (
                        walk_forward["candidate"]
                        .str.startswith(
                            candidate + "__"
                        )
                    )
                ]
            )

            if candidate_history.empty:
                continue

            candidate_history = candidate_history.copy()

            candidate_history["candidate"] = candidate

            stability = (
                self.stability_validator
                .validate(
                    candidate_history
                )
                .iloc[0]
            )

            rows.append(
                {
                    "property_id": (
                        prop["property_id"]
                    ),
                    "property_name": (
                        prop["property_name"]
                    ),
                    "representative_candidate": (
                        candidate
                    ),
                    "years_tested": (
                        stability["years_tested"]
                    ),
                    "survival_ratio": (
                        stability["survival_ratio"]
                    ),
                    "stability_score": (
                        stability["stability_score"]
                    ),
                }
            )

        return pd.DataFrame(rows)
