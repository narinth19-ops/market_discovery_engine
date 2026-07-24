from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import pandas as pd

from src.research.candidate.canonical import (
    canonical_candidate_name,
)


@dataclass(frozen=True)
class InteractionExpansionConfig:
    """
    Configuration for targeted interaction expansion.

    max_base_candidates limits the number of three-way interactions
    eligible for expansion. This prevents the expansion stage from
    degenerating into a full combinatorial search.
    """

    max_base_candidates: int = 50
    expected_base_depth: int = 3
    candidate_column: str = "candidate"
    rank_column: str = "rank"
    stability_score_column: str = "stability_score"

    def __post_init__(self) -> None:
        if self.max_base_candidates <= 0:
            raise ValueError(
                "max_base_candidates must be greater than zero"
            )

        if self.expected_base_depth <= 0:
            raise ValueError(
                "expected_base_depth must be greater than zero"
            )


class InteractionExpander:
    """
    Expand selected three-way interactions into four-way candidates.

    The expander does not evaluate candidates and does not perform
    walk-forward analysis. It only creates targeted candidate proposals.

    Expansion values are learned from candidate_stability so that only
    dimensions and values already observed by the research pipeline are
    used.
    """

    OUTPUT_COLUMNS = [
        "candidate",
        "expanded_filter",
        "base_candidate",
        "added_dimension",
        "added_value",
        "base_rank",
        "base_stability_score",
    ]

    def __init__(
        self,
        config: InteractionExpansionConfig | None = None,
    ) -> None:
        self.config = config or InteractionExpansionConfig()

    def expand(
        self,
        candidate_stability: pd.DataFrame,
        three_way_summary: pd.DataFrame,
        dimension_universe: dict[str, tuple[str, ...]] | None = None,
    ) -> pd.DataFrame:
        self._validate_inputs(
            candidate_stability=candidate_stability,
            three_way_summary=three_way_summary,
        )

        if three_way_summary.empty:
            return self._empty_result()

        value_universe = (
            dimension_universe
            if dimension_universe is not None
            else self._build_value_universe(
                candidate_stability
            )
        )

        stable_candidates = set(
            candidate_stability[
                self.config.candidate_column
            ].dropna()
        )

        base_candidates = self._select_base_candidates(
            three_way_summary=three_way_summary,
            stable_candidates=stable_candidates,
        )

        if base_candidates.empty:
            return self._empty_result()

        records: list[dict[str, object]] = []

        for row in base_candidates.itertuples(index=False):
            row_data = row._asdict()

            base_candidate = str(
                row_data[self.config.candidate_column]
            )

            base_components = self.parse_candidate(
                base_candidate
            )

            used_dimensions = set(base_components)

            for dimension in sorted(value_universe):
                if dimension in used_dimensions:
                    continue

                for value in value_universe[dimension]:
                    expanded_components = {
                        **base_components,
                        dimension: value,
                    }

                    expanded_candidate = self.format_candidate(
                        expanded_components
                    )

                    records.append(
                        {
                            "candidate": expanded_candidate,
                            "expanded_filter": expanded_components.copy(),
                            "base_candidate": canonical_candidate_name(base_components),
                            "added_dimension": dimension,
                            "added_value": value,
                            "base_rank": self._optional_value(
                                row_data,
                                self.config.rank_column,
                            ),
                            "base_stability_score": (
                                self._optional_value(
                                    row_data,
                                    self.config.stability_score_column,
                                )
                            ),
                        }
                    )

        if not records:
            return self._empty_result()

        result = pd.DataFrame.from_records(
            records,
            columns=self.OUTPUT_COLUMNS,
        )

        result = (
            result.drop_duplicates(
                subset=["candidate"],
                keep="first",
            )
            .sort_values(
                by=[
                    "base_rank",
                    "base_candidate",
                    "added_dimension",
                    "added_value",
                ],
                na_position="last",
                kind="stable",
            )
            .reset_index(drop=True)
        )

        return result[self.OUTPUT_COLUMNS]

    def expand_selected_proposals(
        self,
        proposals: pd.DataFrame,
    ) -> pd.DataFrame:
        required_columns = {
            self.config.candidate_column,
            "proposal_rank",
            "priority_score",
            "recommended_dimension",
            "recommended_value",
        }

        self._validate_required_columns(
            frame=proposals,
            required=required_columns,
            frame_name="proposals",
        )

        if proposals.empty:
            return self._empty_result()

        records: list[dict[str, object]] = []

        for row in proposals.itertuples(
            index=False
        ):
            row_data = row._asdict()

            base_candidate = str(
                row_data[
                    self.config.candidate_column
                ]
            )

            base_components = self.parse_candidate(
                base_candidate
            )

            added_dimension = str(
                row_data["recommended_dimension"]
            ).strip()

            added_value = str(
                row_data["recommended_value"]
            ).strip()

            if (
                not added_dimension
                or not added_value
            ):
                raise ValueError(
                    "recommended dimension and value "
                    "must not be empty"
                )

            if added_dimension in base_components:
                raise ValueError(
                    "recommended dimension already exists "
                    "in base candidate"
                )

            expanded_components = {
                **base_components,
                added_dimension: added_value,
            }

            records.append(
                {
                    "candidate": self.format_candidate(
                        expanded_components
                    ),
                    "expanded_filter": (
                        expanded_components.copy()
                    ),
                    "base_candidate": canonical_candidate_name(base_components),
                    "added_dimension": (
                        added_dimension
                    ),
                    "added_value": added_value,
                    "base_rank": row_data[
                        "proposal_rank"
                    ],
                    "base_stability_score": (
                        row_data["priority_score"]
                    ),
                }
            )

        result = pd.DataFrame.from_records(
            records,
            columns=self.OUTPUT_COLUMNS,
        )

        result = (
            result.sort_values(
                by=[
                    "base_rank",
                    "base_candidate",
                    "added_dimension",
                    "added_value",
                ],
                ascending=[
                    True,
                    True,
                    True,
                    True,
                ],
                na_position="last",
                kind="stable",
            )
            .drop_duplicates(
                subset=["candidate"],
                keep="first",
            )
            .reset_index(drop=True)
        )

        return result[
            self.OUTPUT_COLUMNS
        ]

    def _select_base_candidates(
        self,
        three_way_summary: pd.DataFrame,
        stable_candidates: set[object],
    ) -> pd.DataFrame:
        candidate_column = self.config.candidate_column

        selected = three_way_summary.copy()

        selected = selected[
            selected[candidate_column].isin(stable_candidates)
        ].copy()

        selected["_interaction_depth"] = selected[
            candidate_column
        ].map(
            lambda candidate: len(
                self.parse_candidate(str(candidate))
            )
        )

        selected = selected[
            selected["_interaction_depth"]
            == self.config.expected_base_depth
        ].copy()

        if selected.empty:
            return selected.drop(
                columns=["_interaction_depth"],
                errors="ignore",
            )

        sort_columns: list[str] = []
        ascending: list[bool] = []

        if self.config.rank_column in selected.columns:
            sort_columns.append(self.config.rank_column)
            ascending.append(True)
        elif self.config.stability_score_column in selected.columns:
            sort_columns.append(
                self.config.stability_score_column
            )
            ascending.append(False)

        sort_columns.append(candidate_column)
        ascending.append(True)

        selected = selected.sort_values(
            by=sort_columns,
            ascending=ascending,
            na_position="last",
            kind="stable",
        )

        selected = selected.drop_duplicates(
            subset=[candidate_column],
            keep="first",
        )

        selected = selected.head(
            self.config.max_base_candidates
        )

        return selected.drop(
            columns=["_interaction_depth"],
            errors="ignore",
        ).reset_index(drop=True)

    def _build_value_universe(
        self,
        candidate_stability: pd.DataFrame,
    ) -> dict[str, tuple[str, ...]]:
        candidate_column = self.config.candidate_column

        values: dict[str, set[str]] = {}

        for candidate in candidate_stability[
            candidate_column
        ].dropna():
            components = self.parse_candidate(
                str(candidate)
            )

            for dimension, value in components.items():
                values.setdefault(
                    dimension,
                    set(),
                ).add(value)

        return {
            dimension: tuple(sorted(dimension_values))
            for dimension, dimension_values
            in sorted(values.items())
        }

    def _validate_inputs(
        self,
        candidate_stability: pd.DataFrame,
        three_way_summary: pd.DataFrame,
    ) -> None:
        self._validate_required_columns(
            frame=candidate_stability,
            required={self.config.candidate_column},
            frame_name="candidate_stability",
        )

        self._validate_required_columns(
            frame=three_way_summary,
            required={self.config.candidate_column},
            frame_name="three_way_summary",
        )

    @staticmethod
    def _validate_required_columns(
        frame: pd.DataFrame,
        required: set[str],
        frame_name: str,
    ) -> None:
        missing = required - set(frame.columns)

        if missing:
            raise ValueError(
                f"{frame_name} is missing required columns: "
                f"{sorted(missing)}"
            )

    @staticmethod
    def parse_candidate(
        candidate: str,
    ) -> dict[str, str]:
        if not candidate:
            raise ValueError(
                "Candidate must not be empty"
            )

        components: dict[str, str] = {}

        for component in candidate.split("__"):
            if "=" not in component:
                raise ValueError(
                    "Invalid candidate component: "
                    f"{component!r}"
                )

            dimension, value = component.split(
                "=",
                maxsplit=1,
            )

            dimension = dimension.strip()
            value = value.strip()

            if not dimension or not value:
                raise ValueError(
                    "Invalid candidate component: "
                    f"{component!r}"
                )

            if dimension in components:
                raise ValueError(
                    "Duplicate candidate dimension: "
                    f"{dimension!r}"
                )

            components[dimension] = value

        return components

    @staticmethod
    def format_candidate(
        components: Mapping[str, str],
    ) -> str:
        if not components:
            raise ValueError(
                "Candidate components must not be empty"
            )

        return canonical_candidate_name(
            components
        )

    @staticmethod
    def _optional_value(
        row_data: Mapping[str, object],
        column: str,
    ) -> object:
        return row_data.get(
            column,
            pd.NA,
        )

    @classmethod
    def _empty_result(cls) -> pd.DataFrame:
        return pd.DataFrame(
            columns=cls.OUTPUT_COLUMNS
        )
