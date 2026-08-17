from __future__ import annotations

from tests.research.temporal_stability._test_physical_factory import (
    forge_validated_physical_dataset,
    make_validated_physical_dataset,
)

import hashlib
import importlib
import inspect
import re
from dataclasses import fields

import pytest

from src.research.temporal_stability.physical_schema_validation import (
    ValidatedPhysicalDataset,
)


MODULE = (
    "src.research.temporal_stability."
    "physical_dataset_identity"
)

PUBLIC_API = (
    "get_physical_dataset_identity",
)

_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"physical dataset identity boundary is missing: {error}"
        )


def _dataset(**changes: object) -> ValidatedPhysicalDataset:
    values = {
        "source_id": "S02",
        "raw_bytes": b"a\n",
        "sha256": hashlib.sha256(b"a\n").hexdigest(),
        "byte_count": 2,
        "authority_type": "PHYSICAL_FILE",
        "contract_version": 1,
        "source_schema_version": 1,
        "format": "CSV",
        "field_names": ("value",),
        "rows": (("a",),),
    }
    values.update(changes)
    return make_validated_physical_dataset(**values)


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API
    assert callable(
        module.get_physical_dataset_identity
    )


def test_signature_is_exact() -> None:
    signature = inspect.signature(
        _module().get_physical_dataset_identity
    )

    assert tuple(signature.parameters) == (
        "dataset",
    )


def test_identity_is_sha256() -> None:
    identity = (
        _module()
        .get_physical_dataset_identity(_dataset())
    )

    assert _IDENTITY.fullmatch(identity)


def test_identity_is_deterministic() -> None:
    module = _module()

    assert (
        module.get_physical_dataset_identity(_dataset())
        ==
        module.get_physical_dataset_identity(_dataset())
    )


def test_identity_changes_when_raw_bytes_change() -> None:
    module = _module()

    original = _dataset()
    changed_bytes = original.raw_bytes.replace(
        b"candidate-a",
        b"candidate-b",
        1,
    )
    changed = forge_validated_physical_dataset(
        original,
        raw_bytes=changed_bytes,
        sha256=hashlib.sha256(changed_bytes).hexdigest(),
        byte_count=len(changed_bytes),
    )

    assert (
        module.get_physical_dataset_identity(changed)
        !=
        module.get_physical_dataset_identity(original)
    )


def test_rejects_non_exact_dataset() -> None:
    with pytest.raises(TypeError):
        _module().get_physical_dataset_identity(object())


def test_projection_uses_declared_fields() -> None:
    assert tuple(
        field.name
        for field in fields(ValidatedPhysicalDataset)
    ) == (
        "source_id",
        "raw_bytes",
        "sha256",
        "byte_count",
        "authority_type",
        "contract_version",
        "source_schema_version",
        "format",
        "field_names",
        "rows",
    )
