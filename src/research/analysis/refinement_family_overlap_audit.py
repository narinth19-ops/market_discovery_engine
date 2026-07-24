from __future__ import annotations

import itertools

import pandas as pd


class RefinementFamilyOverlapAudit:
    REQUIRED_COLUMNS = {
        "family_id",
        "child_pattern",
        "added_dimension",
        "added_value",
    }

    OUTPUT_COLUMNS = [
        "family_a",
        "family_b",
        "shared_candidates",
        "jaccard_similarity",
        "overlap_classification",
    ]

    def build(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(df)

        families = (
            df.groupby(
                [
                    "added_dimension",
                    "added_value",
                ]
            )["child_pattern"]
            .apply(set)
            .to_dict()
        )

        records: list[dict[str, object]] = []

        family_items = list(
            families.items()
        )

        for (
            left_name,
            right_name,
        ) in itertools.combinations(
            family_items,
            2,
        ):
            left_family, left_members = left_name
            right_family, right_members = right_name

            similarity = self._jaccard_similarity(
                left_members,
                right_members,
            )

            records.append(
                {
                    "family_a": self._format_family(
                        left_family
                    ),
                    "family_b": self._format_family(
                        right_family
                    ),
                    "shared_candidates": len(
                        left_members & right_members
                    ),
                    "jaccard_similarity": similarity,
                    "overlap_classification": (
                        self._classify_overlap(
                            similarity
                        )
                    ),
                }
            )

        return pd.DataFrame(
            records,
            columns=self.OUTPUT_COLUMNS,
        )

    @staticmethod
    def _format_family(
        family: tuple[str, str],
    ) -> str:
        return f"{family[0]}={family[1]}"

    @staticmethod
    def _jaccard_similarity(
        left: set[str],
        right: set[str],
    ) -> float:
        union = left | right

        if not union:
            return 1.0

        return len(
            left & right
        ) / len(union)

    @staticmethod
    def _classify_overlap(
        similarity: float,
    ) -> str:
        if similarity == 0.0:
            return "independent"

        if similarity < 0.5:
            return "low_overlap"

        return "high_overlap"

    @staticmethod
    def _validate_columns(
        df: pd.DataFrame,
    ) -> None:
        missing = (
            RefinementFamilyOverlapAudit.REQUIRED_COLUMNS
            -
            set(df.columns)
        )

        if missing:
            raise ValueError(
                "Missing required columns: "
                f"{sorted(missing)}"
            )
