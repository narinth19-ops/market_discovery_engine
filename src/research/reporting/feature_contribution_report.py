from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class FeatureContributionReportBuilder:
    minimum_candidate_count: int = 5
    alpha_validated_ratio: float = 0.50
    alpha_effect_size: float = 0.03
    stability_threshold: float = 0.75

    OUTPUT_COLUMNS = [
        "feature_family",
        "feature_value",
        "candidate_count",
        "validated_count",
        "validated_ratio",
        "validated_ratio_percentile",
        "mean_effect_size",
        "effect_size_percentile",
        "mean_profit_factor",
        "mean_r",
        "mean_stability_score",
        "stability_percentile",
        "mean_robustness_score",
        "dominance_score",
        "classification",
    ]

    STABILITY_REQUIRED_COLUMNS = {
        "candidate",
        "stability_score",
    }

    SURVIVAL_REQUIRED_COLUMNS = {
        "candidate",
        "mean_r",
        "avg_profit_factor",
        "robustness_score",
    }

    VALIDATED_REQUIRED_COLUMNS = {
        "candidate",
        "effect_size",
        "is_significant",
    }

    def __post_init__(self) -> None:
        if self.minimum_candidate_count <= 0:
            raise ValueError(
                "minimum_candidate_count must be greater than zero"
            )

        for name, value in (
            (
                "alpha_validated_ratio",
                self.alpha_validated_ratio,
            ),
            (
                "stability_threshold",
                self.stability_threshold,
            ),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(
                    f"{name} must be between zero and one"
                )

        if self.alpha_effect_size < 0.0:
            raise ValueError(
                "alpha_effect_size cannot be negative"
            )

    def build(
        self,
        *,
        stability: pd.DataFrame,
        survival: pd.DataFrame,
        validated: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_required_columns(
            stability=stability,
            survival=survival,
            validated=validated,
        )

        stability = self._normalize_candidates(
            stability
        )
        survival = self._normalize_candidates(
            survival
        )
        validated = self._normalize_candidates(
            validated
        )

        self._validate_candidate_uniqueness(
            stability=stability,
            survival=survival,
            validated=validated,
        )

        self._validate_candidate_universe(
            stability=stability,
            survival=survival,
            validated=validated,
        )

        if stability.empty:
            return pd.DataFrame(
                columns=self.OUTPUT_COLUMNS
            )

        combined = (
            stability[
                [
                    "candidate",
                    "stability_score",
                ]
            ]
            .merge(
                survival[
                    [
                        "candidate",
                        "mean_r",
                        "avg_profit_factor",
                        "robustness_score",
                    ]
                ],
                on="candidate",
                how="inner",
                validate="one_to_one",
            )
            .merge(
                validated[
                    [
                        "candidate",
                        "effect_size",
                        "is_significant",
                    ]
                ],
                on="candidate",
                how="inner",
                validate="one_to_one",
            )
        )

        combined["is_significant"] = (
            combined["is_significant"]
            .map(self._normalize_significance)
        )

        expanded = self._expand_candidate_tokens(
            combined
        )

        total_validated_count = int(
            combined["is_significant"].sum()
        )

        grouped = (
            expanded
            .groupby(
                [
                    "feature_family",
                    "feature_value",
                ],
                as_index=False,
                sort=True,
            )
            .agg(
                candidate_count=(
                    "candidate",
                    "nunique",
                ),
                validated_count=(
                    "is_significant",
                    "sum",
                ),
                mean_effect_size=(
                    "effect_size",
                    "mean",
                ),
                mean_profit_factor=(
                    "avg_profit_factor",
                    "mean",
                ),
                mean_r=(
                    "mean_r",
                    "mean",
                ),
                mean_stability_score=(
                    "stability_score",
                    "mean",
                ),
                mean_robustness_score=(
                    "robustness_score",
                    "mean",
                ),
            )
        )

        grouped["candidate_count"] = (
            grouped["candidate_count"]
            .astype(int)
        )

        grouped["validated_count"] = (
            grouped["validated_count"]
            .astype(int)
        )

        grouped["validated_ratio"] = (
            grouped["validated_count"]
            / grouped["candidate_count"]
        )

        if total_validated_count == 0:
            grouped["dominance_score"] = 0.0
        else:
            grouped["dominance_score"] = (
                grouped["validated_count"]
                / total_validated_count
            )

        grouped["validated_ratio_percentile"] = (
            grouped["validated_ratio"]
            .rank(
                pct=True,
                method="average",
            )
        )

        grouped["effect_size_percentile"] = (
            grouped["mean_effect_size"]
            .rank(
                pct=True,
                method="average",
            )
            .fillna(0.0)
        )

        grouped["stability_percentile"] = (
            grouped["mean_stability_score"]
            .rank(
                pct=True,
                method="average",
            )
        )

        grouped["classification"] = grouped.apply(
            self._classify,
            axis=1,
        )

        return (
            grouped[
                self.OUTPUT_COLUMNS
            ]
            .sort_values(
                by=[
                    "classification",
                    "validated_ratio",
                    "mean_effect_size",
                    "mean_stability_score",
                    "candidate_count",
                ],
                ascending=[
                    True,
                    False,
                    False,
                    False,
                    False,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

    def _normalize_candidates(
        self,
        frame: pd.DataFrame,
    ) -> pd.DataFrame:
        normalized = frame.copy(
            deep=True
        )

        normalized["candidate"] = (
            normalized["candidate"]
            .astype(str)
            .map(
                lambda candidate:
                "__".join(
                    sorted(
                        token.strip()
                        for token in candidate.strip().split("__")
                    )
                )
            )
        )

        return normalized

    def _validate_required_columns(
        self,
        *,
        stability: pd.DataFrame,
        survival: pd.DataFrame,
        validated: pd.DataFrame,
    ) -> None:
        sources = (
            (
                "stability",
                stability,
                self.STABILITY_REQUIRED_COLUMNS,
            ),
            (
                "survival",
                survival,
                self.SURVIVAL_REQUIRED_COLUMNS,
            ),
            (
                "validated",
                validated,
                self.VALIDATED_REQUIRED_COLUMNS,
            ),
        )

        for name, frame, required in sources:
            missing = required - set(frame.columns)

            if missing:
                raise ValueError(
                    f"{name} is missing required columns: "
                    f"{sorted(missing)}"
                )

    def _validate_candidate_uniqueness(
        self,
        *,
        stability: pd.DataFrame,
        survival: pd.DataFrame,
        validated: pd.DataFrame,
    ) -> None:
        for name, frame in (
            ("stability", stability),
            ("survival", survival),
            ("validated", validated),
        ):
            if frame["candidate"].duplicated().any():
                raise ValueError(
                    f"{name} contains duplicate candidate rows"
                )

    def _validate_candidate_universe(
        self,
        *,
        stability: pd.DataFrame,
        survival: pd.DataFrame,
        validated: pd.DataFrame,
    ) -> None:
        stability_candidates = set(
            stability["candidate"].astype(str)
        )

        survival_candidates = set(
            survival["candidate"].astype(str)
        )

        validated_candidates = set(
            validated["candidate"].astype(str)
        )

        if not (
            stability_candidates
            == survival_candidates
            == validated_candidates
        ):
            raise ValueError(
                "Input frames do not share the same candidate universe"
            )

    def _expand_candidate_tokens(
        self,
        frame: pd.DataFrame,
    ) -> pd.DataFrame:
        rows: list[dict[str, object]] = []

        metric_columns = [
            "stability_score",
            "mean_r",
            "avg_profit_factor",
            "robustness_score",
            "effect_size",
            "is_significant",
        ]

        for record in frame.to_dict(
            orient="records"
        ):
            candidate = str(
                record["candidate"]
            )

            tokens = candidate.split("__")

            for token in tokens:
                if token.count("=") != 1:
                    raise ValueError(
                        "Malformed candidate token: "
                        f"{token!r} in candidate "
                        f"{candidate!r}"
                    )

                feature_family, feature_value = (
                    token.split(
                        "=",
                        maxsplit=1,
                    )
                )

                feature_family = (
                    feature_family.strip()
                )

                feature_value = (
                    feature_value.strip()
                )

                if (
                    not feature_family
                    or not feature_value
                ):
                    raise ValueError(
                        "Malformed candidate token: "
                        f"{token!r} in candidate "
                        f"{candidate!r}"
                    )

                row: dict[str, object] = {
                    "candidate": candidate,
                    "feature_family": feature_family,
                    "feature_value": feature_value,
                }

                for column in metric_columns:
                    row[column] = record[column]

                rows.append(row)

        return pd.DataFrame.from_records(
            rows
        )

    def _normalize_significance(
        self,
        value: object,
    ) -> bool:
        if isinstance(value, bool):
            return value

        if pd.isna(value):
            return False

        if isinstance(
            value,
            (int, float),
        ):
            return bool(value)

        normalized = str(value).strip().lower()

        if normalized in {
            "true",
            "1",
            "yes",
            "y",
        }:
            return True

        if normalized in {
            "false",
            "0",
            "no",
            "n",
            "",
            "nan",
            "none",
        }:
            return False

        raise ValueError(
            "Unsupported is_significant value: "
            f"{value!r}"
        )

    def _classify(
        self,
        row: pd.Series,
    ) -> str:
        if (
            int(row["candidate_count"])
            < self.minimum_candidate_count
        ):
            return "sparse"

        if (
            float(row["validated_ratio"])
            >= self.alpha_validated_ratio
            and float(row["mean_effect_size"])
            >= self.alpha_effect_size
            and float(row["mean_stability_score"])
            >= self.stability_threshold
        ):
            return "alpha"

        relative_evidence_count = sum(
            (
                float(
                    row["validated_ratio_percentile"]
                )
                >= 0.75,
                float(
                    row["effect_size_percentile"]
                )
                >= 0.75,
                float(
                    row["stability_percentile"]
                )
                >= 0.75,
            )
        )

        if (
            float(row["mean_stability_score"])
            >= self.stability_threshold
        ):
            return "stability"

        if (
            int(row["validated_count"]) > 0
            and float(row["mean_effect_size"]) > 0.0
            and float(row["mean_r"]) > 0.0
            and relative_evidence_count >= 2
        ):
            return "relative_alpha"

        return "noise"
