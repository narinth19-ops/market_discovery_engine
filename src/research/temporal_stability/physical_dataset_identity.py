"""Public deterministic identity boundary for ValidatedPhysicalDataset."""

from __future__ import annotations

from dataclasses import fields
import hashlib
import json

from .physical_schema_validation import (
    ValidatedPhysicalDataset,
)


__all__ = (
    "get_physical_dataset_identity",
)


def _project(value: object) -> object:
    if type(value) is tuple:
        return tuple(
            _project(item)
            for item in value
        )

    if type(value) is bytes:
        return (
            "bytes",
            value.hex(),
        )

    if value is None or type(value) in {
        bool,
        int,
        float,
        str,
    }:
        return value

    raise TypeError(
        "ValidatedPhysicalDataset projection contains unsupported value"
    )


def get_physical_dataset_identity(
    dataset: ValidatedPhysicalDataset,
) -> str:
    """Return canonical identity of an exact ValidatedPhysicalDataset."""

    if type(dataset) is not ValidatedPhysicalDataset:
        raise TypeError(
            "dataset must be an exact ValidatedPhysicalDataset"
        )

    observed_digest = hashlib.sha256(
        dataset.raw_bytes
    ).hexdigest()

    if observed_digest != dataset.sha256:
        raise ValueError(
            "physical dataset raw bytes digest mismatch"
        )

    if dataset.byte_count != len(dataset.raw_bytes):
        raise ValueError(
            "physical dataset byte count mismatch"
        )

    projection = tuple(
        (
            field.name,
            _project(
                getattr(dataset, field.name)
            ),
        )
        for field in fields(dataset)
        if field.name != "_token"
    )

    encoded = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return (
        "sha256:"
        +
        hashlib.sha256(encoded).hexdigest()
    )
