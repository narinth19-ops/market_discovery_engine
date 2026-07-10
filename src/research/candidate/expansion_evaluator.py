from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.reporting.interaction_expander import (
    InteractionExpander,
)


@dataclass(frozen=True)
class ExpansionEvaluatorConfig:
    min_samples: int = 1
    outcome_column: str = "outcome_value"
    candidate_column: str = "candidate"

    def __post_init__(self) -> None:
        if self.min_samples <= 0:
            raise ValueError(
                "min_samples must be greater than zero"
            )


class ExpansionEvaluator:
    OUTPUT_COLUMNS = [
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "sample_size",
        "mean_outcome",
        "win_rate",
        "meets_min_samples",
    ]

    def __init__(
        self,
        config: ExpansionEvaluatorConfig | None = None,
    ) -> None:
        self.config = config or ExpansionEvaluatorConfig()

    def evaluate(
        self,
        observations: pd.DataFrame,
        expansions: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_inputs(
            observations=observations,
            expansions=expansions,
        )

        if expansions.empty:
            return self._empty_result()

        records: list[dict[str, object]] = []

        for expansion in expansions.itertuples(index=False):
            row = expansion._asdict()

            candidate = str(
                row[self.config.candidate_column]
            )

            components = InteractionExpander.parse_candidate(
                candidate
            )

            matched = observations

            for dimension, value in components.items():
                if dimension not in matched.columns:
                    raise ValueError(
                        "observations is missing candidate "
                        f"dimension column: {dimension!r}"
                    )

                matched = matched[
                    matched[dimension].astype(str) == value
                ]

            outcomes = pd.to_numeric(
                matched[self.config.outcome_column],
                errors="coerce",
            ).dropna()

            sample_size = int(len(outcomes))

            mean_outcome = (
                float(outcomes.mean())
                if sample_size > 0
                else float("nan")
            )

            win_rate = (
                float((outcomes > 0).mean())
                if sample_size > 0
                else float("nan")
            )

            records.append(
                {
                    "candidate": candidate,
                    "base_candidate": row.get(
                        "base_candidate",
                        pd.NA,
                    ),
                    "added_dimension": row.get(
                        "added_dimension",
                        pd.NA,
                    ),
                    "added_value": row.get(
                        "added_value",
                        pd.NA,
                    ),
                    "sample_size": sample_size,
                    "mean_outcome": mean_outcome,
                    "win_rate": win_rate,
                    "meets_min_samples": (
                        sample_size >= self.config.min_samples
                    ),
                }
            )

        return pd.DataFrame.from_records(
            records,
            columns=self.OUTPUT_COLUMNS,
        )

    def _validate_inputs(
        self,
        observations: pd.DataFrame,
        expansions: pd.DataFrame,
    ) -> None:
        if self.config.outcome_column not in observations.columns:
            raise ValueError(
                "observations is missing required column: "
                f"{self.config.outcome_column!r}"
            )

        if self.config.candidate_column not in expansions.columns:
            raise ValueError(
                "expansions is missing required column: "
                f"{self.config.candidate_column!r}"
            )

    @classmethod
    def _empty_result(cls) -> pd.DataFrame:
        return pd.DataFrame(
            columns=cls.OUTPUT_COLUMNS
        )
