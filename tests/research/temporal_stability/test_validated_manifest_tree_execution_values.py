"""RED contract for immutable validated-manifest-tree values."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
import inspect

import pytest

from src.research.temporal_stability.source_contract_registry import (
    get_future_package_contract_authority,
)
from src.research.temporal_stability.validated_manifest_tree_execution_values import (
    ManifestTreeEntryValue,
    ValidatedManifestTreeValue,
)


RUN_ID = "sha256:" + ("1" * 64)
RAW_SHA256 = "2" * 64


def _authority():
    return get_future_package_contract_authority().manifest_contract_authority


def _entries() -> tuple[ManifestTreeEntryValue, ...]:
    return tuple(
        ManifestTreeEntryValue(
            relative_path=relative_path,
            byte_count=index,
            sha256=RAW_SHA256,
        )
        for index, relative_path in enumerate(
            _authority().ordered_artifacts
        )
    )


def _value() -> ValidatedManifestTreeValue:
    return ValidatedManifestTreeValue(
        authority=_authority(),
        scientific_run_identity=RUN_ID,
        entries=_entries(),
    )


def test_public_boundary_is_exact() -> None:
    import src.research.temporal_stability.validated_manifest_tree_execution_values as module

    assert module.__all__ == (
        "ManifestTreeEntryValue",
        "ValidatedManifestTreeValue",
    )


def test_manifest_entry_accepts_exact_structural_values() -> None:
    entry = ManifestTreeEntryValue(
        relative_path="artifact.csv",
        byte_count=0,
        sha256=RAW_SHA256,
    )

    assert entry.relative_path == "artifact.csv"
    assert entry.byte_count == 0
    assert entry.sha256 == RAW_SHA256


@pytest.mark.parametrize(
    ("field", "value", "error"),
    (
        ("relative_path", 1, TypeError),
        ("relative_path", "", ValueError),
        ("relative_path", "../artifact.csv", ValueError),
        ("relative_path", "/artifact.csv", ValueError),
        ("relative_path", "a\\\\b.csv", ValueError),
        ("byte_count", True, ValueError),
        ("byte_count", -1, ValueError),
        ("byte_count", 1.0, ValueError),
        ("sha256", "sha256:" + RAW_SHA256, ValueError),
        ("sha256", "A" * 64, ValueError),
        ("sha256", "0" * 63, ValueError),
    ),
)
def test_manifest_entry_rejects_invalid_structure(
    field: str,
    value: object,
    error: type[Exception],
) -> None:
    arguments = {
        "relative_path": "artifact.csv",
        "byte_count": 0,
        "sha256": RAW_SHA256,
    }
    arguments[field] = value

    with pytest.raises(error):
        ManifestTreeEntryValue(**arguments)


def test_value_binds_exact_immutable_manifest_authority() -> None:
    value = _value()

    assert value.authority is _authority()
    assert value.manifest_contract_identity == (
        _authority().contract_identity
    )
    assert value.scientific_run_identity == RUN_ID
    assert value.entries == _entries()


def test_authority_subclasses_and_arbitrary_objects_are_rejected() -> None:
    class AuthorityProxy:
        pass

    with pytest.raises(TypeError):
        ValidatedManifestTreeValue(
            authority=AuthorityProxy(),
            scientific_run_identity=RUN_ID,
            entries=_entries(),
        )


@pytest.mark.parametrize(
    "run_id",
    (
        "",
        "1" * 64,
        "sha256:" + ("A" * 64),
        "sha256:" + ("1" * 63),
        1,
    ),
)
def test_scientific_run_identity_is_exact_prefixed_sha256(
    run_id: object,
) -> None:
    with pytest.raises((TypeError, ValueError)):
        ValidatedManifestTreeValue(
            authority=_authority(),
            scientific_run_identity=run_id,
            entries=_entries(),
        )


def test_entries_must_be_exact_tuple() -> None:
    with pytest.raises(TypeError):
        ValidatedManifestTreeValue(
            authority=_authority(),
            scientific_run_identity=RUN_ID,
            entries=list(_entries()),
        )


def test_entries_must_contain_exact_entry_values() -> None:
    with pytest.raises(TypeError):
        ValidatedManifestTreeValue(
            authority=_authority(),
            scientific_run_identity=RUN_ID,
            entries=tuple(object() for _ in _entries()),
        )


def test_exact_authority_cardinality_is_required() -> None:
    with pytest.raises(ValueError):
        ValidatedManifestTreeValue(
            authority=_authority(),
            scientific_run_identity=RUN_ID,
            entries=_entries()[:-1],
        )


def test_exact_authority_order_is_required() -> None:
    entries = _entries()

    with pytest.raises(ValueError):
        ValidatedManifestTreeValue(
            authority=_authority(),
            scientific_run_identity=RUN_ID,
            entries=tuple(reversed(entries)),
        )


def test_manifest_self_entry_is_rejected() -> None:
    entries = list(_entries())
    entries[0] = ManifestTreeEntryValue(
        relative_path=_authority().manifest_path,
        byte_count=0,
        sha256=RAW_SHA256,
    )

    with pytest.raises(ValueError):
        ValidatedManifestTreeValue(
            authority=_authority(),
            scientific_run_identity=RUN_ID,
            entries=tuple(entries),
        )


def test_value_is_deeply_immutable() -> None:
    value = _value()

    with pytest.raises(FrozenInstanceError):
        value.entries = ()

    with pytest.raises(FrozenInstanceError):
        value.entries[0].sha256 = "3" * 64

    assert type(value.entries) is tuple


def test_raw_manifest_bytes_are_not_exposed() -> None:
    value = _value()

    assert not hasattr(value, "raw_bytes")
    assert not hasattr(value, "content_bytes")
    assert all(
        not hasattr(entry, "content_bytes")
        for entry in value.entries
    )


def test_carrier_has_no_registry_io_or_publication_dependency() -> None:
    import src.research.temporal_stability.validated_manifest_tree_execution_values as module

    source = inspect.getsource(module)

    assert "source_contract_registry" not in source
    assert "publication" not in source.lower()
    assert "pathlib" not in source
    assert "import json" not in source
    assert "import os" not in source
    assert "open(" not in source
