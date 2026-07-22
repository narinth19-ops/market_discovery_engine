from __future__ import annotations

from collections.abc import Mapping, Sequence

import pandas as pd

from src.research.candidate.generator import Candidate


class LogicalMaskRedundancyPruner:
    def prune(
        self,
        *,
        candidates: Sequence[Candidate],
        masks: Mapping[str, pd.Series],
    ) -> list[Candidate]:
        candidate_list = list(candidates)

        self._validate_masks(
            candidates=candidate_list,
            masks=masks,
        )

        retained: list[Candidate] = []

        for candidate in candidate_list:
            if self._is_redundant(
                candidate=candidate,
                candidates=candidate_list,
                masks=masks,
            ):
                continue

            retained.append(candidate)

        return retained

    def _validate_masks(
        self,
        *,
        candidates: Sequence[Candidate],
        masks: Mapping[str, pd.Series],
    ) -> None:
        for candidate in candidates:
            if candidate.name not in masks:
                raise KeyError(
                    "Missing mask for candidate: "
                    f"{candidate.name}"
                )

    def _is_redundant(
        self,
        *,
        candidate: Candidate,
        candidates: Sequence[Candidate],
        masks: Mapping[str, pd.Series],
    ) -> bool:
        child_filter_count = len(candidate.filters)

        if child_filter_count <= 1:
            return False

        child_mask = masks[candidate.name]

        for possible_parent in candidates:
            if possible_parent is candidate:
                continue

            if len(possible_parent.filters) != (
                child_filter_count - 1
            ):
                continue

            if not self._is_direct_parent(
                parent=possible_parent,
                child=candidate,
            ):
                continue

            parent_mask = masks[possible_parent.name]

            if child_mask.equals(parent_mask):
                return True

        return False

    def _is_direct_parent(
        self,
        *,
        parent: Candidate,
        child: Candidate,
    ) -> bool:
        return all(
            dimension in child.filters
            and child.filters[dimension] == value
            for dimension, value in parent.filters.items()
        )
