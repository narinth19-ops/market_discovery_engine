from __future__ import annotations

from typing import Protocol

import pandas as pd


class WalkForwardEvaluator(Protocol):
    def evaluate(
        self,
        candidates: pd.DataFrame,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        ...


class ExpansionDiscoveryPipeline:
    OUTPUT_COLUMNS = [
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "test_year",
        "count",
        "mean_r",
        "win_rate",
    ]

    REQUIRED_EXPANSION_COLUMNS = {
        "candidate",
    }

    def __init__(
        self,
        walk_forward_evaluator: WalkForwardEvaluator,
    ) -> None:
        self.walk_forward_evaluator = walk_forward_evaluator

    def run(
        self,
        expansions: pd.DataFrame,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_expansions(expansions)

        if expansions.empty:
            return self._empty_result()

        evaluation = self.walk_forward_evaluator.evaluate(
            candidates=expansions,
            observations=observations,
        )

        metadata_columns = [
            "candidate",
            "base_candidate",
            "added_dimension",
            "added_value",
        ]

        metadata = expansions[
            [
                column
                for column in metadata_columns
                if column in expansions.columns
            ]
        ].drop_duplicates(
            subset=["candidate"],
            keep="first",
        )

        result = evaluation.merge(
            metadata,
            on="candidate",
            how="left",
            validate="many_to_one",
        )

        for column in self.OUTPUT_COLUMNS:
            if column not in result.columns:
                result[column] = pd.NA

        return result[
            self.OUTPUT_COLUMNS
        ].reset_index(drop=True)

    def _validate_expansions(
        self,
        expansions: pd.DataFrame,
    ) -> None:
        missing = (
            self.REQUIRED_EXPANSION_COLUMNS
            - set(expansions.columns)
        )

        if missing:
            raise ValueError(
                "expansions is missing required columns: "
                f"{sorted(missing)}"
            )

    @classmethod
    def _empty_result(cls) -> pd.DataFrame:
        return pd.DataFrame(
            columns=cls.OUTPUT_COLUMNS
        )
