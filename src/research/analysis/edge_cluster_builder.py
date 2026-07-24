from __future__ import annotations

from collections.abc import Iterable

import pandas as pd


class EdgeClusterBuilder:
    REQUIRED_COLUMNS = {
        "canonical_rank",
        "pattern",
    }

    OUTPUT_COLUMNS = [
        "cluster_id",
        "canonical_rank",
        "pattern",
        "cluster_representative",
        "cluster_size",
        "similarity_to_representative",
    ]

    def __init__(
        self,
        *,
        minimum_similarity: float = 0.50,
    ) -> None:
        if not 0.0 <= minimum_similarity <= 1.0:
            raise ValueError(
                "minimum similarity must be between "
                "0.0 and 1.0"
            )

        self.minimum_similarity = float(
            minimum_similarity
        )

    def build(
        self,
        canonical_patterns: pd.DataFrame,
    ) -> pd.DataFrame:
        if canonical_patterns.empty:
            raise ValueError(
                "canonical patterns must not be empty"
            )

        missing_columns = (
            self.REQUIRED_COLUMNS
            - set(canonical_patterns.columns)
        )

        if missing_columns:
            missing = ", ".join(
                sorted(missing_columns)
            )
            raise ValueError(
                "canonical patterns are missing "
                f"required columns: {missing}"
            )

        frame = canonical_patterns.copy()

        frame["pattern"] = frame[
            "pattern"
        ].map(
            self._canonicalize_pattern
        )

        frame["_components"] = frame[
            "pattern"
        ].map(
            self._parse_pattern
        )

        frame = (
            frame.sort_values(
                by=[
                    "canonical_rank",
                    "pattern",
                ],
                ascending=[
                    True,
                    True,
                ],
                kind="stable",
            )
            .drop_duplicates(
                subset=["pattern"],
                keep="first",
            )
            .reset_index(drop=True)
        )

        clusters: list[dict[str, object]] = []
        assignments: list[dict[str, object]] = []

        for _, row in frame.iterrows():
            pattern = str(row["pattern"])
            components = row["_components"]

            matching_cluster = (
                self._find_matching_cluster(
                    components=components,
                    clusters=clusters,
                )
            )

            if matching_cluster is None:
                matching_cluster = {
                    "cluster_number": (
                        len(clusters) + 1
                    ),
                    "representative": pattern,
                    "representative_components": (
                        components
                    ),
                    "members": [],
                }
                clusters.append(
                    matching_cluster
                )

            similarity = self._jaccard_similarity(
                components,
                matching_cluster[
                    "representative_components"
                ],
            )

            matching_cluster["members"].append(
                pattern
            )

            assignments.append(
                {
                    "cluster_number": (
                        matching_cluster[
                            "cluster_number"
                        ]
                    ),
                    "canonical_rank": row[
                        "canonical_rank"
                    ],
                    "pattern": pattern,
                    "cluster_representative": (
                        matching_cluster[
                            "representative"
                        ]
                    ),
                    "similarity_to_representative": (
                        similarity
                    ),
                }
            )

        cluster_sizes = {
            int(cluster["cluster_number"]): len(
                cluster["members"]
            )
            for cluster in clusters
        }

        result = pd.DataFrame.from_records(
            assignments
        )

        result["cluster_id"] = result[
            "cluster_number"
        ].map(
            lambda number: (
                f"CLUSTER_{int(number):04d}"
            )
        )

        result["cluster_size"] = result[
            "cluster_number"
        ].map(
            cluster_sizes
        )

        result = (
            result.sort_values(
                by=[
                    "canonical_rank",
                    "pattern",
                ],
                ascending=[
                    True,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    def _find_matching_cluster(
        self,
        *,
        components: frozenset[str],
        clusters: list[dict[str, object]],
    ) -> dict[str, object] | None:
        matches: list[
            tuple[
                float,
                int,
                dict[str, object],
            ]
        ] = []

        for cluster in clusters:
            similarity = self._jaccard_similarity(
                components,
                cluster[
                    "representative_components"
                ],
            )

            if similarity < self.minimum_similarity:
                continue

            matches.append(
                (
                    similarity,
                    -int(
                        cluster[
                            "cluster_number"
                        ]
                    ),
                    cluster,
                )
            )

        if not matches:
            return None

        return max(
            matches,
            key=lambda match: (
                match[0],
                match[1],
            ),
        )[2]

    @classmethod
    def _canonicalize_pattern(
        cls,
        pattern: object,
    ) -> str:
        return "__".join(
            sorted(
                cls._parse_pattern(
                    pattern
                )
            )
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
            component.strip()
            for component in pattern.split("__")
            if component.strip()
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
