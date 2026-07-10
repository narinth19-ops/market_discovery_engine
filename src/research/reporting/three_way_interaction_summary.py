from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import pandas as pd


@dataclass(frozen=True)
class CandidateCondition:
    dimension: str
    value: str

    @property
    def expression(self) -> str:
        return f"{self.dimension}={self.value}"


@dataclass(frozen=True)
class ThreeWayInteractionSummary:
    """
    Build a deterministic summary of three-way candidate interactions.

    The component does not read or write files. It converts an existing
    candidate-level DataFrame into a three-way interaction DataFrame and
    records all two-way parent candidate identities.
    """

    candidate_column: str = "candidate"

    PREFERRED_METRIC_COLUMNS = (
        "fold_count",
        "positive_fold_count",
        "positive_fold_ratio",
        "mean_outcome",
        "median_outcome",
        "outcome_std",
        "min_fold_outcome",
        "max_fold_outcome",
        "worst_fold_outcome",
        "mean_sample_count",
        "min_sample_count",
        "fold_coverage_ratio",
        "sign_consistency",
        "sample_reliability",
        "stability_score",
    )

    def build(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(df)

        data = df.copy(deep=True)

        records: list[dict[str, object]] = []

        metric_columns = [
            column
            for column in self.PREFERRED_METRIC_COLUMNS
            if column in data.columns
        ]

        for _, row in data.iterrows():
            candidate = row[self.candidate_column]
            conditions = self._parse_candidate(candidate)

            if len(conditions) != 3:
                continue

            record = self._build_record(
                candidate=candidate,
                conditions=conditions,
            )

            for column in metric_columns:
                record[column] = row[column]

            records.append(record)

        output_columns = [
            self.candidate_column,
            "interaction_depth",
            "dimension_1",
            "value_1",
            "dimension_2",
            "value_2",
            "dimension_3",
            "value_3",
            "parent_12",
            "parent_13",
            "parent_23",
            *metric_columns,
        ]

        result = pd.DataFrame.from_records(
            records,
            columns=output_columns,
        )

        if result.empty:
            return result

        sort_columns = [
            column
            for column in (
                "stability_score",
                "mean_outcome",
                "positive_fold_ratio",
            )
            if column in result.columns
        ]

        if sort_columns:
            result = result.sort_values(
                by=sort_columns,
                ascending=[False] * len(sort_columns),
                kind="stable",
            )

        return result.reset_index(drop=True)

    def _validate_columns(
        self,
        df: pd.DataFrame,
    ) -> None:
        if self.candidate_column not in df.columns:
            raise ValueError(
                "Missing required columns: "
                f"['{self.candidate_column}']"
            )

    def _parse_candidate(
        self,
        candidate: object,
    ) -> tuple[CandidateCondition, ...]:
        if not isinstance(candidate, str):
            raise ValueError(
                "Candidate identity must be a string"
            )

        expressions = candidate.split("__")

        conditions: list[CandidateCondition] = []

        for expression in expressions:
            if "=" not in expression:
                raise ValueError(
                    "Malformed candidate condition: "
                    f"{expression!r}"
                )

            dimension, value = expression.split(
                "=",
                maxsplit=1,
            )

            if not dimension or not value:
                raise ValueError(
                    "Malformed candidate condition: "
                    f"{expression!r}"
                )

            conditions.append(
                CandidateCondition(
                    dimension=dimension,
                    value=value,
                )
            )

        return tuple(conditions)

    def _build_record(
        self,
        *,
        candidate: str,
        conditions: tuple[CandidateCondition, ...],
    ) -> dict[str, object]:
        parents = [
            self._build_parent(pair)
            for pair in combinations(
                conditions,
                2,
            )
        ]

        return {
            self.candidate_column: candidate,
            "interaction_depth": 3,
            "dimension_1": conditions[0].dimension,
            "value_1": conditions[0].value,
            "dimension_2": conditions[1].dimension,
            "value_2": conditions[1].value,
            "dimension_3": conditions[2].dimension,
            "value_3": conditions[2].value,
            "parent_12": parents[0],
            "parent_13": parents[1],
            "parent_23": parents[2],
        }

    def _build_parent(
        self,
        conditions: tuple[
            CandidateCondition,
            CandidateCondition,
        ],
    ) -> str:
        return "__".join(
            condition.expression
            for condition in conditions
        )
