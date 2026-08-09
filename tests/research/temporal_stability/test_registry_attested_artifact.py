from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, is_dataclass, replace
import hashlib
import importlib
import json

import pytest


ARTIFACT_IDENTITY = "sha256:" + "a" * 64
PRIMITIVE_IDS = ("COMPARE_SCALAR", "COUNT_ROWS")


def _registry():
    return importlib.import_module(
        "src.research.temporal_stability.primitive_contract_registry"
    )


def _binding_module():
    return importlib.import_module(
        "src.research.temporal_stability.primitive_registry_binding"
    )


def _artifact_module():
    try:
        return importlib.import_module(
            "src.research.temporal_stability.registry_attested_artifact"
        )
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.2.2 attested artifact boundary is missing: {error}")


def _inventory_identity() -> str:
    registry = _registry()
    primitive_order = tuple(
        contract.primitive_id.value for contract in registry.get_primitive_contracts()
    )
    preimage = {
        "primitive_registry_version": registry.get_primitive_registry_version(),
        "registry_authority_identity": (
            registry.get_primitive_contract_authority_identity()
        ),
        "primitive_order": list(primitive_order),
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _binding():
    registry = _registry()
    return _binding_module().bind_primitive_registry(
        PRIMITIVE_IDS,
        registry_version=registry.get_primitive_registry_version(),
        registry_authority_identity=(
            registry.get_primitive_contract_authority_identity()
        ),
        primitive_inventory_identity=_inventory_identity(),
    )


def _attestation_identity(binding: object) -> str:
    preimage = {
        "artifact_identity": ARTIFACT_IDENTITY,
        "registry_version": binding.registry_version,
        "registry_authority_identity": binding.registry_authority_identity,
        "primitive_inventory_identity": binding.primitive_inventory_identity,
        "primitive_ids": list(binding.primitive_ids),
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _attest(binding: object | None = None):
    return _artifact_module().attest_registry_artifact(
        ARTIFACT_IDENTITY,
        primitive_ids=PRIMITIVE_IDS,
        registry_binding=_binding() if binding is None else binding,
    )


def test_artifact_without_registry_binding_is_rejected() -> None:
    module = _artifact_module()
    with pytest.raises((TypeError, ValueError)):
        module.attest_registry_artifact(
            ARTIFACT_IDENTITY,
            primitive_ids=PRIMITIVE_IDS,
            registry_binding=None,
        )


def test_artifact_rejects_registry_version_mismatch() -> None:
    malformed = replace(_binding(), registry_version=2)
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _attest(malformed)


def test_artifact_rejects_registry_authority_identity_mismatch() -> None:
    malformed = replace(
        _binding(), registry_authority_identity="sha256:" + "1" * 64
    )
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _attest(malformed)


def test_artifact_rejects_primitive_inventory_identity_mismatch() -> None:
    malformed = replace(
        _binding(), primitive_inventory_identity="sha256:" + "2" * 64
    )
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _attest(malformed)


def test_primitive_string_only_artifact_is_rejected() -> None:
    module = _artifact_module()
    with pytest.raises(TypeError):
        module.attest_registry_artifact(
            ARTIFACT_IDENTITY,
            primitive_ids=PRIMITIVE_IDS,
        )
    with pytest.raises((TypeError, ValueError)):
        module.attest_registry_artifact(
            {"artifact_identity": ARTIFACT_IDENTITY, "primitive_ids": PRIMITIVE_IDS}
        )


def test_artifact_requires_canonical_resolved_contract_objects() -> None:
    registry = _registry()
    binding = _binding()
    copied = tuple(replace(contract) for contract in binding.contracts)
    assert copied == binding.contracts
    assert all(left is not right for left, right in zip(copied, binding.contracts))
    malformed = replace(binding, contracts=copied)
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _attest(malformed)

    attested = _attest()
    assert all(
        contract is registry.get_primitive_contract(primitive_id)
        for primitive_id, contract in zip(
            attested.primitive_ids, attested.resolved_contracts, strict=True
        )
    )


def test_artifact_attestation_is_deterministic() -> None:
    binding = _binding()
    left = _attest(binding)
    right = _attest(binding)
    assert left == right
    assert left is not right
    assert left.attestation_identity == right.attestation_identity
    assert left.attestation_identity == _attestation_identity(binding)


def test_artifact_attestation_metadata_is_deeply_immutable() -> None:
    value = _attest()
    assert is_dataclass(value)
    assert value.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(value)) == (
        "artifact_identity",
        "attestation_identity",
        "registry_version",
        "registry_authority_identity",
        "primitive_inventory_identity",
        "primitive_ids",
        "resolved_contracts",
    )
    assert all(
        type(item) is tuple
        for item in (value.primitive_ids, value.resolved_contracts)
    )
    with pytest.raises(FrozenInstanceError):
        value.artifact_identity = "sha256:" + "b" * 64
