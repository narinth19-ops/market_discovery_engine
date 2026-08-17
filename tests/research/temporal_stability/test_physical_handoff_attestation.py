from __future__ import annotations

from tests.research.temporal_stability._test_physical_factory import (
    forge_validated_physical_dataset,
    make_validated_physical_dataset,
)

import hashlib
from dataclasses import replace

import pytest

from src.research.temporal_stability.physical_dataset_identity import (
    get_physical_dataset_identity,
)
from src.research.temporal_stability.physical_schema_validation import (
    ValidatedPhysicalDataset,
)


def _dataset() -> ValidatedPhysicalDataset:
    return make_validated_physical_dataset(
        source_id="S02",
        raw_bytes=b"source\n",
        sha256=hashlib.sha256(b"source\n").hexdigest(),
        byte_count=len(b"source\n"),
        authority_type="source-authority",
        contract_version=1,
        source_schema_version=1,
        format="csv",
        field_names=("value",),
        rows=(("source",),),
    )


def test_physical_dataset_identity_is_deterministic() -> None:
    dataset = _dataset()

    assert (
        get_physical_dataset_identity(dataset)
        ==
        get_physical_dataset_identity(dataset)
    )


def test_physical_dataset_identity_changes_when_bytes_change() -> None:
    first = _dataset()

    changed_bytes = first.raw_bytes.replace(
        b"candidate-a",
        b"candidate-b",
        1,
    )

    changed = forge_validated_physical_dataset(
        first,
        raw_bytes=changed_bytes,
        sha256=hashlib.sha256(changed_bytes).hexdigest(),
        byte_count=len(changed_bytes),
    )

    assert (
        get_physical_dataset_identity(first)
        !=
        get_physical_dataset_identity(changed)
    )


def test_physical_dataset_rejects_changed_bytes_with_old_digest() -> None:
    dataset = forge_validated_physical_dataset(
        _dataset(),
        raw_bytes=b"changed\n",
    )

    with pytest.raises((TypeError, ValueError)):
        get_physical_dataset_identity(dataset)


def test_physical_dataset_rejects_invalid_byte_count() -> None:
    dataset = forge_validated_physical_dataset(
        _dataset(),
        byte_count=999,
    )

    with pytest.raises((TypeError, ValueError)):
        get_physical_dataset_identity(dataset)


def test_physical_dataset_requires_exact_type() -> None:
    with pytest.raises(TypeError):
        get_physical_dataset_identity(object())
