from __future__ import annotations

from collections.abc import Iterable

import pandas as pd


class RefinementEdgeClusterOverlapAudit:
    REFINEMENT_REQUIRED_COLUMNS = {
        "family_id",
        "candidate",
        "incremental_edge_score",
        "mean_yearly_r",
    }

    CLUSTER_REQUIRED_COLUMNS = {
        "cluster_id",
        "cluster_representative",
    }

    OUTPUT_COLUMNS = [
        "family_id",
        "candidate",
        "matched_cluster_id",
        "matched_cluster_representative",
        "jaccard_similarity",
        "overlap_classification",
        "incremental_edge_score",
        "mean_yearly_r",
    ]

    def build(
        self,
        refinement: pd.DataFrame,
        clusters: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            refinement,
            self.REFINEMENT_REQUIRED_COLUMNS,
            "refinement",
        )

        self._validate_columns(
            clusters,
            self.CLUSTER_REQUIRED_COLUMNS,
            "clusters",
        )

        records: list[dict[str, object]] = []

        for _, row in refinement.iterrows():
            best_cluster = None
            best_similarity = -1.0

            candidate_components = self._parse_pattern(
                row["candidate"]
            )

            for _, cluster_row in clusters.iterrows():
                similarity = self._jaccard_similarity(
                    candidate_components,
                    self._parse_pattern(
                        cluster_row[
                            "cluster_representative"
                        ]
                    ),
                )

                if similarity > best_similarity:
                    best_similarity = similarity
                    best_cluster = cluster_row

            records.append(
                {
                    "family_id": row["family_id"],
                    "candidate": row["candidate"],
                    "matched_cluster_id": (
                        best_cluster["cluster_id"]
                        if best_cluster is not None
                        else None
                    ),
                    "matched_cluster_representative": (
                        best_cluster[
                            "cluster_representative"
                        ]
                        if best_cluster is not None
                        else None
                    ),
                    "jaccard_similarity": best_similarity,
                    "overlap_classification": (
                        self._classify_overlap(
                            best_similarity
                        )
                    ),
                    "incremental_edge_score": (
                        row["incremental_edge_score"]
                    ),
                    "mean_yearly_r": (
                        row["mean_yearly_r"]
                    ),
                }
            )

        return pd.DataFrame.from_records(
            records,
            columns=self.OUTPUT_COLUMNS,
        )

    @staticmethod
    def _parse_pattern(
        pattern: object,
    ) -> frozenset[str]:
        if not isinstance(pattern, str):
            raise ValueError(
                "pattern values must be strings"
            )

        components = frozenset(
            part.strip()
            for part in pattern.split("__")
            if part.strip()
        )

        if not components:
            raise ValueError(
                "pattern values must not be empty"
            )

        return components

    @staticmethod
    def _jaccard_similarity(
        left: Iterable[str],
        right: Iterable[str],
    ) -> float:
        left_set = frozenset(left)
        right_set = frozenset(right)

        union = left_set | right_set

        if not union:
            return 1.0

        return len(
            left_set & right_set
        ) / len(union)

    @staticmethod
    def _classify_overlap(
        similarity: float,
    ) -> str:
        if similarity == 1.0:
            return "exact_cluster_match"

        if similarity >= 0.5:
            return "cluster_overlap"

        return "independent"

    @staticmethod
    def _validate_columns(
        frame: pd.DataFrame,
        required: set[str],
        name: str,
    ) -> None:
        missing = required - set(frame.columns)

        if missing:
            raise ValueError(
                f"{name} missing columns: {sorted(missing)}"
            )
