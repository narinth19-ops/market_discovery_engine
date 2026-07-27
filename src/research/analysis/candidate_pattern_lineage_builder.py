from __future__ import annotations

from collections.abc import Mapping
from itertools import combinations
from typing import Any

import pandas as pd

from src.research.analysis.pattern_identity_normalizer import (
    PatternIdentityNormalizer,
)
from src.research.candidate.canonical import (
    canonical_candidate_name,
)
from src.research.candidate.parser import (
    CandidateParser,
)


class CandidatePatternLineageBuilder:
    SELECTION_REQUIRED_COLUMNS = {
        "candidate",
        "selected",
    }

    CANONICAL_REQUIRED_COLUMNS = {
        "canonical_rank",
        "pattern",
        "selection_reason",
    }

    CLUSTER_REQUIRED_COLUMNS = {
        "cluster_id",
        "canonical_rank",
        "pattern",
        "cluster_representative",
        "similarity_to_representative",
    }

    OUTPUT_COLUMNS = [
        "lineage_id",
        "candidate",
        "candidate_selected",
        "membership_status",
        "relationship",
        "canonical_pattern",
        "canonical_rank",
        "canonical_selection_reason",
        "cluster_id",
        "cluster_representative",
        "similarity_to_representative",
    ]

    def __init__(
        self,
        *,
        base_filters: Mapping[str, Any] | None = None,
    ) -> None:
        self._parser = CandidateParser()
        self._normalizer = PatternIdentityNormalizer(
            base_filters=base_filters,
        )

    def build(
        self,
        *,
        selection_report: pd.DataFrame,
        canonical_patterns: pd.DataFrame,
        clusters: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            frame=selection_report,
            required=self.SELECTION_REQUIRED_COLUMNS,
            frame_name="selection report",
        )
        self._validate_columns(
            frame=canonical_patterns,
            required=self.CANONICAL_REQUIRED_COLUMNS,
            frame_name="canonical patterns",
        )
        self._validate_columns(
            frame=clusters,
            required=self.CLUSTER_REQUIRED_COLUMNS,
            frame_name="clusters",
        )

        selection = self._prepare_selection(
            selection_report
        )
        canonical = self._prepare_canonical_patterns(
            canonical_patterns
        )
        prepared_clusters = self._prepare_clusters(
            clusters
        )

        self._validate_cluster_contract(
            canonical=canonical,
            clusters=prepared_clusters,
        )

        canonical_by_components = {
            row["_components"]: row
            for _, row in canonical.iterrows()
        }
        cluster_by_pattern = {
            row["pattern"]: row
            for _, row in prepared_clusters.iterrows()
        }
        pattern_sizes = sorted(
            {
                len(components)
                for components in canonical_by_components
            }
        )

        records: list[dict[str, object]] = []

        for _, candidate_row in selection.iterrows():
            matches = self._find_matches(
                candidate_components=(
                    candidate_row["_normalized_components"]
                ),
                canonical_by_components=(
                    canonical_by_components
                ),
                pattern_sizes=pattern_sizes,
            )

            if not matches:
                records.append(
                    self._no_match_record(
                        candidate_row
                    )
                )
                continue

            for canonical_row in matches:
                cluster_row = cluster_by_pattern[
                    canonical_row["pattern"]
                ]
                records.append(
                    {
                        "candidate": candidate_row[
                            "candidate"
                        ],
                        "candidate_selected": (
                            candidate_row["selected"]
                        ),
                        "membership_status": "matched",
                        "relationship": (
                            "contains_canonical_pattern"
                        ),
                        "canonical_pattern": (
                            canonical_row["pattern"]
                        ),
                        "canonical_rank": (
                            canonical_row[
                                "canonical_rank"
                            ]
                        ),
                        (
                            "canonical_selection_reason"
                        ): canonical_row[
                            "selection_reason"
                        ],
                        "cluster_id": cluster_row[
                            "cluster_id"
                        ],
                        "cluster_representative": (
                            cluster_row[
                                "cluster_representative"
                            ]
                        ),
                        (
                            "similarity_to_representative"
                        ): cluster_row[
                            (
                                "similarity_to_"
                                "representative"
                            )
                        ],
                    }
                )

        result = pd.DataFrame.from_records(
            records
        )
        result["_status_order"] = result[
            "membership_status"
        ].map(
            {
                "matched": 0,
                "no_canonical_pattern": 1,
            }
        )
        result = (
            result.sort_values(
                by=[
                    "candidate",
                    "_status_order",
                    "canonical_rank",
                    "canonical_pattern",
                    "cluster_id",
                ],
                ascending=True,
                na_position="last",
                kind="stable",
            )
            .drop(
                columns=["_status_order"]
            )
            .reset_index(drop=True)
        )

        width = max(
            6,
            len(str(len(result))),
        )
        result.insert(
            0,
            "lineage_id",
            [
                f"LINEAGE_{index:0{width}d}"
                for index in range(
                    1,
                    len(result) + 1,
                )
            ],
        )

        self._validate_output(
            result=result,
            expected_candidates=set(
                selection["candidate"]
            ),
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    def _prepare_selection(
        self,
        frame: pd.DataFrame,
    ) -> pd.DataFrame:
        prepared = frame.loc[
            :,
            ["candidate", "selected"],
        ].copy()
        prepared["candidate"] = prepared[
            "candidate"
        ].map(
            self._canonicalize_candidate
        )
        prepared["selected"] = prepared[
            "selected"
        ].map(
            self._normalize_boolean
        )

        duplicates = prepared["candidate"].duplicated(
            keep=False
        )
        if duplicates.any():
            raise ValueError(
                "duplicate canonical candidate "
                "in selection report"
            )

        if prepared.empty:
            raise ValueError(
                "selection report must not be empty"
            )

        prepared["_normalized_components"] = (
            prepared["candidate"].map(
                self._normalized_components
            )
        )

        return prepared.sort_values(
            "candidate",
            kind="stable",
        ).reset_index(drop=True)

    def _prepare_canonical_patterns(
        self,
        frame: pd.DataFrame,
    ) -> pd.DataFrame:
        prepared = frame.loc[
            :,
            [
                "canonical_rank",
                "pattern",
                "selection_reason",
            ],
        ].copy()

        if prepared.empty:
            prepared["_components"] = pd.Series(
                dtype=object
            )
            return prepared

        prepared["pattern"] = prepared[
            "pattern"
        ].map(
            self._normalize_required_pattern
        )
        prepared["canonical_rank"] = prepared[
            "canonical_rank"
        ].map(
            self._positive_integer
        )

        if prepared["pattern"].duplicated(
            keep=False
        ).any():
            raise ValueError(
                "duplicate canonical pattern"
            )
        if prepared["canonical_rank"].duplicated(
            keep=False
        ).any():
            raise ValueError(
                "duplicate canonical rank"
            )
        if prepared[
            "selection_reason"
        ].isna().any():
            raise ValueError(
                "canonical selection_reason "
                "must not be missing"
            )

        prepared["_components"] = prepared[
            "pattern"
        ].map(
            lambda value: frozenset(
                PatternIdentityNormalizer.parse(
                    value
                )
            )
        )

        return prepared.sort_values(
            [
                "canonical_rank",
                "pattern",
            ],
            kind="stable",
        ).reset_index(drop=True)

    def _prepare_clusters(
        self,
        frame: pd.DataFrame,
    ) -> pd.DataFrame:
        prepared = frame.loc[
            :,
            [
                "cluster_id",
                "canonical_rank",
                "pattern",
                "cluster_representative",
                "similarity_to_representative",
            ],
        ].copy()

        if prepared.empty:
            return prepared

        prepared["pattern"] = prepared[
            "pattern"
        ].map(
            self._normalize_required_pattern
        )
        prepared["cluster_representative"] = prepared[
            "cluster_representative"
        ].map(
            self._normalize_required_pattern
        )
        prepared["canonical_rank"] = prepared[
            "canonical_rank"
        ].map(
            self._positive_integer
        )

        if prepared["pattern"].duplicated(
            keep=False
        ).any():
            raise ValueError(
                "duplicate cluster pattern assignment"
            )
        if prepared["cluster_id"].isna().any():
            raise ValueError(
                "cluster_id must not be missing"
            )

        similarity = pd.to_numeric(
            prepared[
                "similarity_to_representative"
            ],
            errors="coerce",
        )
        if (
            similarity.isna().any()
            or (~similarity.between(0.0, 1.0)).any()
        ):
            raise ValueError(
                "similarity_to_representative "
                "must be finite and between 0 and 1"
            )
        prepared[
            "similarity_to_representative"
        ] = similarity.astype(float)

        return prepared.sort_values(
            [
                "canonical_rank",
                "pattern",
            ],
            kind="stable",
        ).reset_index(drop=True)

    @staticmethod
    def _validate_cluster_contract(
        *,
        canonical: pd.DataFrame,
        clusters: pd.DataFrame,
    ) -> None:
        canonical_patterns = set(
            canonical["pattern"]
        )
        cluster_patterns = set(
            clusters["pattern"]
        )
        if canonical_patterns != cluster_patterns:
            raise ValueError(
                "cluster pattern set must exactly match "
                "canonical pattern set"
            )

        if canonical.empty:
            return

        ranks = canonical.set_index(
            "pattern"
        )["canonical_rank"]
        cluster_ranks = clusters.set_index(
            "pattern"
        )["canonical_rank"]
        if not ranks.sort_index().equals(
            cluster_ranks.sort_index()
        ):
            raise ValueError(
                "cluster canonical ranks must match "
                "canonical patterns"
            )

    @staticmethod
    def _find_matches(
        *,
        candidate_components: frozenset[str],
        canonical_by_components: dict[
            frozenset[str],
            pd.Series,
        ],
        pattern_sizes: list[int],
    ) -> list[pd.Series]:
        matches: list[pd.Series] = []
        ordered_components = tuple(
            sorted(candidate_components)
        )

        for size in pattern_sizes:
            if size > len(ordered_components):
                continue
            for subset in combinations(
                ordered_components,
                size,
            ):
                match = canonical_by_components.get(
                    frozenset(subset)
                )
                if match is not None:
                    matches.append(match)

        return sorted(
            matches,
            key=lambda row: (
                int(row["canonical_rank"]),
                str(row["pattern"]),
            ),
        )

    @staticmethod
    def _no_match_record(
        candidate_row: pd.Series,
    ) -> dict[str, object]:
        return {
            "candidate": candidate_row["candidate"],
            "candidate_selected": candidate_row[
                "selected"
            ],
            "membership_status": (
                "no_canonical_pattern"
            ),
            "relationship": "no_canonical_pattern",
            "canonical_pattern": pd.NA,
            "canonical_rank": pd.NA,
            "canonical_selection_reason": pd.NA,
            "cluster_id": pd.NA,
            "cluster_representative": pd.NA,
            "similarity_to_representative": pd.NA,
        }

    def _canonicalize_candidate(
        self,
        candidate: object,
    ) -> str:
        if not isinstance(candidate, str):
            raise ValueError(
                "candidate values must be strings"
            )
        return canonical_candidate_name(
            self._parser.parse(candidate)
        )

    def _normalized_components(
        self,
        candidate: str,
    ) -> frozenset[str]:
        normalized = self._normalizer.normalize(
            candidate
        )
        if normalized is None:
            return frozenset()
        return frozenset(
            PatternIdentityNormalizer.parse(
                normalized
            )
        )

    def _normalize_required_pattern(
        self,
        pattern: object,
    ) -> str:
        normalized = self._normalizer.normalize(
            pattern
        )
        if normalized is None:
            raise ValueError(
                "canonical pattern must contain "
                "a non-base component"
            )
        return normalized

    @staticmethod
    def _normalize_boolean(
        value: object,
    ) -> bool:
        if isinstance(value, bool):
            return value
        if value in (1, "1", "true", "True"):
            return True
        if value in (0, "0", "false", "False"):
            return False
        raise ValueError(
            "selected values must be booleans"
        )

    @staticmethod
    def _positive_integer(
        value: object,
    ) -> int:
        try:
            normalized = int(value)
        except (TypeError, ValueError) as error:
            raise ValueError(
                "canonical_rank must be "
                "a positive integer"
            ) from error
        if normalized <= 0 or float(value) != normalized:
            raise ValueError(
                "canonical_rank must be "
                "a positive integer"
            )
        return normalized

    @staticmethod
    def _validate_columns(
        *,
        frame: pd.DataFrame,
        required: set[str],
        frame_name: str,
    ) -> None:
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(
                f"{frame_name} is missing required columns: "
                + ", ".join(sorted(missing))
            )

    @staticmethod
    def _validate_output(
        *,
        result: pd.DataFrame,
        expected_candidates: set[str],
    ) -> None:
        if set(result["candidate"]) != expected_candidates:
            raise RuntimeError(
                "lineage output candidate set mismatch"
            )
        matched = result.loc[
            result["membership_status"].eq("matched")
        ]
        if matched.duplicated(
            ["candidate", "canonical_pattern"]
        ).any():
            raise RuntimeError(
                "duplicate candidate-pattern lineage"
            )
        no_match = result.loc[
            result["membership_status"].eq(
                "no_canonical_pattern"
            )
        ]
        if no_match["candidate"].duplicated().any():
            raise RuntimeError(
                "duplicate no_canonical_pattern disposition"
            )
        overlap = set(matched["candidate"]) & set(
            no_match["candidate"]
        )
        if overlap:
            raise RuntimeError(
                "candidate cannot be both matched "
                "and no_canonical_pattern"
            )
