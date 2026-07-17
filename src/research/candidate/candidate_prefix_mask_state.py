from __future__ import annotations

from typing import Protocol, TypeVar

import pandas as pd


MaskT = TypeVar("MaskT")


class AtomicMaskIndex(Protocol[MaskT]):
    def get(
        self,
        observations: pd.DataFrame,
        column: str,
        value: object,
    ) -> MaskT:
        ...


class CandidatePrefixMaskState:
    def __init__(self) -> None:
        self._previous_filters: tuple[
            tuple[str, object],
            ...,
        ] = ()
        self._prefix_masks: list[object] = []

    def get(
        self,
        observations: pd.DataFrame,
        filters: tuple[
            tuple[str, object],
            ...,
        ],
        atomic_mask_index: AtomicMaskIndex[MaskT],
    ) -> MaskT:
        if not filters:
            raise ValueError(
                "filters must contain at least one filter"
            )

        common_prefix_length = 0

        for previous, current in zip(
            self._previous_filters,
            filters,
        ):
            if previous != current:
                break

            common_prefix_length += 1

        prefix_masks = self._prefix_masks[
            :common_prefix_length
        ]

        if common_prefix_length:
            mask = prefix_masks[-1]
        else:
            first_column, first_value = filters[0]
            mask = atomic_mask_index.get(
                observations=observations,
                column=first_column,
                value=first_value,
            )
            prefix_masks.append(mask)
            common_prefix_length = 1

        for column, value in filters[
            common_prefix_length:
        ]:
            if (
                isinstance(mask, pd.Series)
                and not mask.any()
            ):
                prefix_masks.append(mask)
                continue

            atomic_mask = atomic_mask_index.get(
                observations=observations,
                column=column,
                value=value,
            )
            mask = mask & atomic_mask  # type: ignore[operator]
            prefix_masks.append(mask)

        self._previous_filters = filters
        self._prefix_masks = prefix_masks

        return mask  # type: ignore[return-value]
