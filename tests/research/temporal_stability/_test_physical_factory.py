from __future__ import annotations

from src.research.temporal_stability.physical_schema_validation import (
    ValidatedPhysicalDataset,
    _PHYSICAL_DATASET_TOKEN,
)


def make_validated_physical_dataset(
    **kwargs: object,
) -> ValidatedPhysicalDataset:
    kwargs.pop("_token", None)

    return ValidatedPhysicalDataset(
        _token=_PHYSICAL_DATASET_TOKEN,
        **kwargs,
    )
