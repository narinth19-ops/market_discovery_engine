from __future__ import annotations

from dataclasses import dataclass
import math
from collections.abc import Mapping, Sequence

import pandas as pd

from src.research.candidate.canonical import (
    canonical_candidate_name,
)


@dataclass(frozen=True)
class ExpansionCandidateSelectorConfig:
    max_parent_candidates: int = 50
    max_parents_per_cluster: int = 1
    max_recommendations_per_parent: int = 3
    minimum_contribution_candidate_count: int = 5

    robustness_weight: float = 0.70
    contribution_weight: float = 0.20
    canonical_weight: float = 0.10

    def __post_init__(self) -> None:
        positive_limits = (
            (
                "max_parent_candidates",
                self.max_parent_candidates,
            ),
            (
                "max_parents_per_cluster",
                self.max_parents_per_cluster,
            ),
            (
                "max_recommendations_per_parent",
                self.max_recommendations_per_parent,
            ),
            (
                "minimum_contribution_candidate_count",
                self.minimum_contribution_candidate_count,
            ),
        )

        for name, value in positive_limits:
            if value <= 0:
                raise ValueError(
                    f"{name} must be greater than zero"
                )

        weights = (
            self.robustness_weight,
            self.contribution_weight,
            self.canonical_weight,
        )

        if any(
            weight < 0.0
            for weight in weights
        ):
            raise ValueError(
                "selector weights must be non-negative"
            )

        if not math.isclose(
            sum(weights),
            1.0,
            rel_tol=0.0,
            abs_tol=1e-9,
        ):
            raise ValueError(
                "selector weights must sum to 1.0"
            )


class ExpansionCandidateSelector:
    REGISTRY_REQUIRED_COLUMNS = {
        "edge_id",
        "candidate",
    }

    CANONICAL_REQUIRED_COLUMNS = {
        "canonical_rank",
        "pattern",
    }

    CLUSTER_REQUIRED_COLUMNS = {
        "cluster_id",
        "canonical_rank",
        "pattern",
    }

    LEGACY_CONTRIBUTION_REQUIRED_COLUMNS = {
        "feature",
        "candidate_count",
        "significant_ratio",
        "mean_robustness",
        "mean_r",
        "mean_effect_size",
    }

    REPORT_CONTRIBUTION_REQUIRED_COLUMNS = {
        "feature_family",
        "feature_value",
        "candidate_count",
        "validated_ratio",
        "mean_robustness_score",
        "mean_r",
        "mean_effect_size",
        "dominance_score",
    }

    ROBUSTNESS_REQUIRED_COLUMNS = {
        "robustness_rank",
        "edge_id",
        "candidate",
        "composite_robustness_score",
    }

    OUTPUT_COLUMNS = [
        "proposal_rank",
        "candidate",
        "priority_score",
        "robustness_rank",
        "composite_robustness_score",
        "cluster_id",
        "canonical_rank",
        "recommended_dimension",
        "recommended_value",
        "contribution_score",
        "selection_reason",
    ]

    def __init__(
        self,
        *,
        config: (
            ExpansionCandidateSelectorConfig
            | None
        ) = None,
    ) -> None:
        self.config = (
            config
            or ExpansionCandidateSelectorConfig()
        )

    def select(
        self,
        *,
        registry: pd.DataFrame,
        canonical_patterns: pd.DataFrame,
        clusters: pd.DataFrame,
        feature_contribution: pd.DataFrame,
        robustness_ranking: pd.DataFrame,
        dimension_universe: Mapping[
            str,
            Sequence[object],
        ],
    ) -> pd.DataFrame:
        self._validate_inputs(
            registry=registry,
            canonical_patterns=canonical_patterns,
            clusters=clusters,
            feature_contribution=feature_contribution,
            robustness_ranking=robustness_ranking,
            dimension_universe=dimension_universe,
        )

        registry = self._prepare_registry(
            registry
        )

        robustness = self._prepare_robustness(
            robustness_ranking
        )

        canonical = self._prepare_canonical(
            canonical_patterns
        )

        cluster_frame = self._prepare_clusters(
            clusters
        )

        contributions = self._prepare_contributions(
            feature_contribution=feature_contribution,
            dimension_universe=dimension_universe,
        )

        if contributions.empty:
            return self._empty_result()

        parents = self._build_parent_frame(
            registry=registry,
            robustness=robustness,
            canonical=canonical,
            clusters=cluster_frame,
        )

        if parents.empty:
            return self._empty_result()

        parents = self._select_parents(
            parents
        )

        records: list[dict[str, object]] = []

        for parent in parents.to_dict(
            orient="records"
        ):
            candidate = str(
                parent["candidate"]
            )

            used_dimensions = set(
                self._parse_candidate(
                    candidate
                )
            )

            eligible = contributions.loc[
                ~contributions[
                    "recommended_dimension"
                ].isin(
                    used_dimensions
                )
            ].copy()

            eligible = eligible.head(
                self.config
                .max_recommendations_per_parent
            )

            canonical_score = (
                self._inverse_rank_score(
                    parent["canonical_rank"],
                    maximum_rank=(
                        parents[
                            "canonical_rank"
                        ].max()
                    ),
                )
            )

            for contribution in eligible.to_dict(
                orient="records"
            ):
                priority_score = (
                    self.config.robustness_weight
                    * float(
                        parent[
                            "composite_robustness_score"
                        ]
                    )
                    + self.config.contribution_weight
                    * float(
                        contribution[
                            "contribution_score"
                        ]
                    )
                    + self.config.canonical_weight
                    * canonical_score
                )

                records.append(
                    {
                        "candidate": candidate,
                        "priority_score": (
                            priority_score
                        ),
                        "robustness_rank": parent[
                            "robustness_rank"
                        ],
                        "composite_robustness_score": (
                            parent[
                                "composite_robustness_score"
                            ]
                        ),
                        "cluster_id": parent[
                            "cluster_id"
                        ],
                        "canonical_rank": parent[
                            "canonical_rank"
                        ],
                        "recommended_dimension": (
                            contribution[
                                "recommended_dimension"
                            ]
                        ),
                        "recommended_value": (
                            contribution[
                                "recommended_value"
                            ]
                        ),
                        "contribution_score": (
                            contribution[
                                "contribution_score"
                            ]
                        ),
                        "selection_reason": (
                            "robust_canonical_cluster_"
                            "contribution"
                        ),
                    }
                )

        if not records:
            return self._empty_result()

        result = pd.DataFrame.from_records(
            records
        )

        result = (
            result.drop_duplicates(
                subset=[
                    "candidate",
                    "recommended_dimension",
                    "recommended_value",
                ],
                keep="first",
            )
            .sort_values(
                by=[
                    "priority_score",
                    "robustness_rank",
                    "canonical_rank",
                    "candidate",
                    "recommended_dimension",
                    "recommended_value",
                ],
                ascending=[
                    False,
                    True,
                    True,
                    True,
                    True,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

        result.insert(
            0,
            "proposal_rank",
            range(
                1,
                len(result) + 1,
            ),
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    def _build_parent_frame(
        self,
        *,
        registry: pd.DataFrame,
        robustness: pd.DataFrame,
        canonical: pd.DataFrame,
        clusters: pd.DataFrame,
    ) -> pd.DataFrame:
        parents = registry.merge(
            robustness,
            on=[
                "edge_id",
                "candidate",
            ],
            how="inner",
            validate="one_to_one",
        )

        parents["pattern"] = parents[
            "candidate"
        ].map(
            self._remove_base_filter
        )

        parents = parents.merge(
            canonical[
                [
                    "pattern",
                    "canonical_rank",
                ]
            ],
            on="pattern",
            how="inner",
            validate="many_to_one",
        )

        parents = parents.merge(
            clusters[
                [
                    "pattern",
                    "cluster_id",
                ]
            ],
            on="pattern",
            how="inner",
            validate="many_to_one",
        )

        return (
            parents.sort_values(
                by=[
                    "robustness_rank",
                    "canonical_rank",
                    "candidate",
                ],
                ascending=[
                    True,
                    True,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

    def _select_parents(
        self,
        parents: pd.DataFrame,
    ) -> pd.DataFrame:
        selected = (
            parents.groupby(
                "cluster_id",
                sort=False,
                group_keys=False,
            )
            .head(
                self.config
                .max_parents_per_cluster
            )
            .sort_values(
                by=[
                    "robustness_rank",
                    "canonical_rank",
                    "candidate",
                ],
                ascending=[
                    True,
                    True,
                    True,
                ],
                kind="stable",
            )
            .head(
                self.config
                .max_parent_candidates
            )
            .reset_index(drop=True)
        )

        return selected

    def _prepare_registry(
        self,
        registry: pd.DataFrame,
    ) -> pd.DataFrame:
        frame = registry.loc[
            :,
            [
                "edge_id",
                "candidate",
            ],
        ].copy()

        frame["candidate"] = frame[
            "candidate"
        ].map(
            self._canonicalize_candidate
        )

        if frame["candidate"].duplicated().any():
            raise ValueError(
                "registry contains duplicate candidate"
            )

        if frame["edge_id"].duplicated().any():
            raise ValueError(
                "registry contains duplicate edge_id"
            )

        return frame

    def _prepare_robustness(
        self,
        robustness: pd.DataFrame,
    ) -> pd.DataFrame:
        frame = robustness.loc[
            :,
            [
                "robustness_rank",
                "edge_id",
                "candidate",
                "composite_robustness_score",
            ],
        ].copy()

        frame["candidate"] = frame[
            "candidate"
        ].map(
            self._canonicalize_candidate
        )

        if frame["candidate"].duplicated().any():
            raise ValueError(
                "robustness ranking contains "
                "duplicate candidate"
            )

        frame[
            "composite_robustness_score"
        ] = self._finite_numeric(
            frame[
                "composite_robustness_score"
            ],
            name="composite_robustness_score",
        )

        frame["robustness_rank"] = (
            self._finite_numeric(
                frame["robustness_rank"],
                name="robustness_rank",
            )
        )

        return frame

    def _prepare_canonical(
        self,
        canonical: pd.DataFrame,
    ) -> pd.DataFrame:
        frame = canonical.loc[
            :,
            [
                "canonical_rank",
                "pattern",
            ],
        ].copy()

        frame["pattern"] = frame[
            "pattern"
        ].map(
            self._canonicalize_pattern
        )

        frame = (
            frame.sort_values(
                by=[
                    "canonical_rank",
                    "pattern",
                ],
                kind="stable",
            )
            .drop_duplicates(
                subset=["pattern"],
                keep="first",
            )
            .reset_index(drop=True)
        )

        return frame

    def _prepare_clusters(
        self,
        clusters: pd.DataFrame,
    ) -> pd.DataFrame:
        frame = clusters.loc[
            :,
            [
                "cluster_id",
                "canonical_rank",
                "pattern",
            ],
        ].copy()

        frame["pattern"] = frame[
            "pattern"
        ].map(
            self._canonicalize_pattern
        )

        frame = (
            frame.sort_values(
                by=[
                    "canonical_rank",
                    "pattern",
                ],
                kind="stable",
            )
            .drop_duplicates(
                subset=["pattern"],
                keep="first",
            )
            .reset_index(drop=True)
        )

        return frame

    def _prepare_contributions(
        self,
        *,
        feature_contribution: pd.DataFrame,
        dimension_universe: Mapping[
            str,
            Sequence[object],
        ],
    ) -> pd.DataFrame:
        frame = feature_contribution.copy()

        frame = frame.loc[
            pd.to_numeric(
                frame["candidate_count"],
                errors="coerce",
            ).ge(
                self.config
                .minimum_contribution_candidate_count
            )
        ].copy()

        if frame.empty:
            return pd.DataFrame(
                columns=[
                    "recommended_dimension",
                    "recommended_value",
                    "contribution_score",
                ]
            )

        if self._uses_report_contribution_schema(
            frame
        ):
            frame["recommended_dimension"] = (
                frame["feature_family"]
                .astype(str)
                .str.strip()
            )
            frame["recommended_value"] = (
                frame["feature_value"]
                .astype(str)
                .str.strip()
            )
        else:
            parsed = frame["feature"].map(
                self._parse_feature
            )

            frame["recommended_dimension"] = (
                parsed.map(
                    lambda item: item[0]
                )
            )

            frame["recommended_value"] = (
                parsed.map(
                    lambda item: item[1]
                )
            )

        allowed_values = {
            str(dimension): {
                str(value)
                for value in values
            }
            for dimension, values
            in dimension_universe.items()
        }

        frame = frame.loc[
            [
                dimension in allowed_values
                and value
                in allowed_values[dimension]
                for dimension, value in zip(
                    frame[
                        "recommended_dimension"
                    ],
                    frame[
                        "recommended_value"
                    ],
                    strict=True,
                )
            ]
        ].copy()

        if frame.empty:
            return pd.DataFrame(
                columns=[
                    "recommended_dimension",
                    "recommended_value",
                    "contribution_score",
                ]
            )

        if self._uses_report_contribution_schema(
            frame
        ):
            frame["contribution_score"] = (
                self._min_max_normalize(
                    frame["dominance_score"]
                )
            )
        else:
            component_scores = [
                self._min_max_normalize(
                    frame[column]
                )
                for column in (
                    "significant_ratio",
                    "mean_robustness",
                    "mean_r",
                    "mean_effect_size",
                )
            ]

            frame["contribution_score"] = sum(
                component_scores
            ) / len(component_scores)

        return (
            frame.sort_values(
                by=[
                    "contribution_score",
                    "candidate_count",
                    "recommended_dimension",
                    "recommended_value",
                ],
                ascending=[
                    False,
                    False,
                    True,
                    True,
                ],
                kind="stable",
            )
            .drop_duplicates(
                subset=[
                    "recommended_dimension",
                    "recommended_value",
                ],
                keep="first",
            )
            .reset_index(drop=True)
        )

    def _validate_inputs(
        self,
        *,
        registry: pd.DataFrame,
        canonical_patterns: pd.DataFrame,
        clusters: pd.DataFrame,
        feature_contribution: pd.DataFrame,
        robustness_ranking: pd.DataFrame,
        dimension_universe: Mapping[
            str,
            Sequence[object],
        ],
    ) -> None:
        self._validate_required_columns(
            frame=registry,
            required=self.REGISTRY_REQUIRED_COLUMNS,
            frame_name="registry",
        )

        self._validate_required_columns(
            frame=canonical_patterns,
            required=self.CANONICAL_REQUIRED_COLUMNS,
            frame_name="canonical patterns",
        )

        self._validate_required_columns(
            frame=clusters,
            required=self.CLUSTER_REQUIRED_COLUMNS,
            frame_name="clusters",
        )

        self._validate_contribution_columns(
            feature_contribution
        )

        self._validate_required_columns(
            frame=robustness_ranking,
            required=self.ROBUSTNESS_REQUIRED_COLUMNS,
            frame_name="robustness ranking",
        )

        if not dimension_universe:
            raise ValueError(
                "dimension universe must not be empty"
            )

    @classmethod
    def _validate_contribution_columns(
        cls,
        frame: pd.DataFrame,
    ) -> None:
        columns = set(frame.columns)

        if (
            cls.LEGACY_CONTRIBUTION_REQUIRED_COLUMNS
            <= columns
            or cls.REPORT_CONTRIBUTION_REQUIRED_COLUMNS
            <= columns
        ):
            return

        legacy_missing = sorted(
            cls.LEGACY_CONTRIBUTION_REQUIRED_COLUMNS
            - columns
        )
        report_missing = sorted(
            cls.REPORT_CONTRIBUTION_REQUIRED_COLUMNS
            - columns
        )

        raise ValueError(
            "feature contribution does not match a "
            "supported schema; "
            f"legacy missing columns: {legacy_missing}; "
            f"report missing columns: {report_missing}"
        )

    @classmethod
    def _uses_report_contribution_schema(
        cls,
        frame: pd.DataFrame,
    ) -> bool:
        return (
            cls.REPORT_CONTRIBUTION_REQUIRED_COLUMNS
            <= set(frame.columns)
        )

    @staticmethod
    def _validate_required_columns(
        *,
        frame: pd.DataFrame,
        required: set[str],
        frame_name: str,
    ) -> None:
        missing = required - set(
            frame.columns
        )

        if missing:
            raise ValueError(
                f"{frame_name} is missing required columns: "
                f"{sorted(missing)}"
            )

    @staticmethod
    def _parse_candidate(
        candidate: str,
    ) -> dict[str, str]:
        components: dict[str, str] = {}

        for token in candidate.split("__"):
            dimension, separator, value = (
                token.partition("=")
            )

            if (
                not separator
                or not dimension.strip()
                or not value.strip()
            ):
                raise ValueError(
                    "Malformed candidate token: "
                    f"{token!r}"
                )

            dimension = dimension.strip()
            value = value.strip()

            if dimension in components:
                raise ValueError(
                    "Duplicate candidate dimension: "
                    f"{dimension!r}"
                )

            components[dimension] = value

        return components

    @classmethod
    def _canonicalize_candidate(
        cls,
        candidate: object,
    ) -> str:
        if not isinstance(
            candidate,
            str,
        ):
            raise ValueError(
                "candidate values must be strings"
            )

        return canonical_candidate_name(
            cls._parse_candidate(
                candidate
            )
        )

    @classmethod
    def _canonicalize_pattern(
        cls,
        pattern: object,
    ) -> str:
        return cls._canonicalize_candidate(
            pattern
        )

    @classmethod
    def _remove_base_filter(
        cls,
        candidate: str,
    ) -> str:
        components = cls._parse_candidate(
            candidate
        )

        components.pop(
            "atr_regime",
            None,
        )

        return canonical_candidate_name(
            components
        )

    @staticmethod
    def _parse_feature(
        feature: object,
    ) -> tuple[str, str]:
        if not isinstance(feature, str):
            raise ValueError(
                "feature values must be strings"
            )

        dimension, separator, value = (
            feature.partition("=")
        )

        dimension = dimension.strip()
        value = value.strip()

        if (
            not separator
            or not dimension
            or not value
        ):
            raise ValueError(
                "Malformed feature value: "
                f"{feature!r}"
            )

        return (
            dimension,
            value,
        )

    @staticmethod
    def _finite_numeric(
        values: pd.Series,
        *,
        name: str,
    ) -> pd.Series:
        numeric = pd.to_numeric(
            values,
            errors="coerce",
        )

        if (
            numeric.isna().any()
            or not numeric.map(
                math.isfinite
            ).all()
        ):
            raise ValueError(
                f"{name} must contain finite values"
            )

        return numeric.astype(float)

    @classmethod
    def _min_max_normalize(
        cls,
        values: pd.Series,
    ) -> pd.Series:
        numeric = cls._finite_numeric(
            values,
            name=str(values.name),
        )

        minimum = float(
            numeric.min()
        )
        maximum = float(
            numeric.max()
        )

        if math.isclose(
            minimum,
            maximum,
            rel_tol=0.0,
            abs_tol=1e-15,
        ):
            return pd.Series(
                1.0,
                index=numeric.index,
                dtype=float,
            )

        return (
            (numeric - minimum)
            / (maximum - minimum)
        ).clip(
            lower=0.0,
            upper=1.0,
        )

    @staticmethod
    def _inverse_rank_score(
        rank: object,
        *,
        maximum_rank: object,
    ) -> float:
        numeric_rank = float(rank)
        numeric_maximum = float(
            maximum_rank
        )

        if numeric_maximum <= 1.0:
            return 1.0

        return 1.0 - (
            (numeric_rank - 1.0)
            / (numeric_maximum - 1.0)
        )

    @classmethod
    def _empty_result(
        cls,
    ) -> pd.DataFrame:
        return pd.DataFrame(
            columns=cls.OUTPUT_COLUMNS
        )
