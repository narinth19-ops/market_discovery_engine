from __future__ import annotations

import pandas as pd

from src.research.robustness.edge_stability import (
    EdgeStabilityValidator,
)


def _candidate_tokens(
    candidate: str,
) -> set[str]:
    return set(
        candidate.split("__")
    )


def _is_property_family_match(
    representative_candidate: str,
    candidate: str,
) -> bool:
    return _candidate_tokens(
        representative_candidate
    ).issubset(
        _candidate_tokens(
            candidate
        )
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

    def _aggregate_property_years(
        self,
        history: pd.DataFrame,
    ) -> pd.DataFrame:
        return (
            history
            .groupby(
                "test_year",
                as_index=False,
            )
            .agg(
                {
                    "candidate": "first",
                    "mean_r": "mean",
                    "count": "sum",
                }
            )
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

            candidate_history = walk_forward[
                walk_forward["candidate"]
                .apply(
                    lambda value:
                    _is_property_family_match(
                        candidate,
                        value,
                    )
                )
            ]

            if candidate_history.empty:
                continue

            candidate_history = candidate_history.copy()

            candidate_history["candidate"] = candidate

            candidate_history = (
                self._aggregate_property_years(
                    candidate_history
                )
            )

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
