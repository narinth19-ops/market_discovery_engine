from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class CandidateStabilityAnalyzer:
    """
    Analyze candidate stability across walk-forward folds.

    Stability is intentionally separated from effect strength.
    """

    candidate_columns: tuple[str, ...]
    fold_column: str = "fold"
    outcome_column: str = "mean_outcome"
    sample_count_column: str = "sample_count"
    expected_fold_count: int | None = None
    minimum_reliable_sample_count: int = 100

    METRIC_COLUMNS = (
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

    def __post_init__(self) -> None:
        if not self.candidate_columns:
            raise ValueError(
                "candidate_columns must contain at least one column"
            )

        if (
            self.expected_fold_count is not None
            and self.expected_fold_count <= 0
        ):
            raise ValueError(
                "expected_fold_count must be greater than zero"
            )

        if self.minimum_reliable_sample_count <= 0:
            raise ValueError(
                "minimum_reliable_sample_count must be greater than zero"
            )

    @property
    def output_columns(self) -> list[str]:
        return [
            *self.candidate_columns,
            *self.METRIC_COLUMNS,
        ]

    def analyze(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(df)

        if df.empty:
            return pd.DataFrame(
                columns=self.output_columns
            )

        data = df.copy(deep=True)

        self._validate_values(data)
        self._validate_candidate_fold_uniqueness(data)

        expected_fold_count = self._resolve_expected_fold_count(
            data
        )

        records: list[dict[str, object]] = []

        grouped = data.groupby(
            list(self.candidate_columns),
            dropna=False,
            sort=True,
        )

        for candidate_values, group in grouped:
            records.append(
                self._build_candidate_record(
                    candidate_values=candidate_values,
                    group=group,
                    expected_fold_count=expected_fold_count,
                )
            )

        result = pd.DataFrame.from_records(
            records,
            columns=self.output_columns,
        )

        return result.sort_values(
            by=[
                "stability_score",
                "positive_fold_ratio",
                "fold_count",
            ],
            ascending=[
                False,
                False,
                False,
            ],
            kind="stable",
        ).reset_index(drop=True)

    def _validate_columns(
        self,
        df: pd.DataFrame,
    ) -> None:
        required_columns = {
            *self.candidate_columns,
            self.fold_column,
            self.outcome_column,
            self.sample_count_column,
        }

        missing = required_columns - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

    def _validate_values(
        self,
        data: pd.DataFrame,
    ) -> None:
        if data[self.fold_column].isna().any():
            raise ValueError(
                f"{self.fold_column} contains missing values"
            )

        if data[self.outcome_column].isna().any():
            raise ValueError(
                f"{self.outcome_column} contains missing values"
            )

        if data[self.sample_count_column].isna().any():
            raise ValueError(
                f"{self.sample_count_column} contains missing values"
            )

        if (data[self.sample_count_column] < 0).any():
            raise ValueError(
                f"{self.sample_count_column} cannot contain negative values"
            )

    def _validate_candidate_fold_uniqueness(
        self,
        data: pd.DataFrame,
    ) -> None:
        identity_columns = [
            *self.candidate_columns,
            self.fold_column,
        ]

        duplicate_mask = data.duplicated(
            subset=identity_columns,
            keep=False,
        )

        if duplicate_mask.any():
            raise ValueError(
                "Duplicate candidate-fold rows found. "
                "Each candidate must have at most one row per fold."
            )

    def _resolve_expected_fold_count(
        self,
        data: pd.DataFrame,
    ) -> int:
        if self.expected_fold_count is not None:
            return self.expected_fold_count

        return int(
            data[self.fold_column].nunique()
        )

    def _build_candidate_record(
        self,
        *,
        candidate_values: object,
        group: pd.DataFrame,
        expected_fold_count: int,
    ) -> dict[str, object]:
        normalized_values = self._normalize_group_key(
            candidate_values
        )

        record: dict[str, object] = dict(
            zip(
                self.candidate_columns,
                normalized_values,
                strict=True,
            )
        )

        outcomes = group[
            self.outcome_column
        ].astype(float)

        sample_counts = group[
            self.sample_count_column
        ].astype(float)

        fold_count = int(
            group[self.fold_column].nunique()
        )

        positive_fold_count = int(
            (outcomes > 0.0).sum()
        )

        positive_fold_ratio = (
            positive_fold_count / fold_count
        )

        fold_coverage_ratio = min(
            fold_count / expected_fold_count,
            1.0,
        )

        signs = outcomes.apply(
            lambda value: 1 if value > 0 else -1 if value < 0 else 0
        )

        sign_consistency = float(
            abs(signs.sum()) / fold_count
        )

        min_sample_count = float(
            sample_counts.min()
        )

        sample_reliability = min(
            min_sample_count
            / self.minimum_reliable_sample_count,
            1.0,
        )

        stability_score = (
            positive_fold_ratio
            * fold_coverage_ratio
            * sample_reliability
        )

        record.update(
            {
                "fold_count": fold_count,
                "positive_fold_count": positive_fold_count,
                "positive_fold_ratio": positive_fold_ratio,
                "mean_outcome": float(
                    outcomes.mean()
                ),
                "median_outcome": float(
                    outcomes.median()
                ),
                "outcome_std": float(
                    outcomes.std(ddof=0)
                ),
                "min_fold_outcome": float(
                    outcomes.min()
                ),
                "max_fold_outcome": float(
                    outcomes.max()
                ),
                "worst_fold_outcome": float(
                    outcomes.min()
                ),
                "mean_sample_count": float(
                    sample_counts.mean()
                ),
                "min_sample_count": min_sample_count,
                "fold_coverage_ratio": fold_coverage_ratio,
                "sign_consistency": sign_consistency,
                "sample_reliability": sample_reliability,
                "stability_score": stability_score,
            }
        )

        return record

    def _normalize_group_key(
        self,
        candidate_values: object,
    ) -> tuple[object, ...]:
        if len(self.candidate_columns) == 1:
            if isinstance(candidate_values, tuple):
                if len(candidate_values) != 1:
                    raise ValueError(
                        "Expected one group-key value "
                        "for a single candidate column"
                    )

                return (
                    candidate_values[0],
                )

            return (
                candidate_values,
            )

        if not isinstance(candidate_values, tuple):
            raise TypeError(
                "Expected tuple group key "
                "for multiple candidate columns"
            )

        return candidate_values
