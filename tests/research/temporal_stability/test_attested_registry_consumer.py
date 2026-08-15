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
    return importlib.import_module(
        "src.research.temporal_stability.registry_attested_artifact"
    )


def _consumer_module():
    try:
        return importlib.import_module(
            "src.research.temporal_stability.attested_registry_consumer"
        )
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.3 attested registry consumer is missing: {error}")


def _inventory_identity() -> str:
    registry = _registry()
    preimage = {
        "primitive_registry_version": registry.get_primitive_registry_version(),
        "registry_authority_identity": (
            registry.get_primitive_contract_authority_identity()
        ),
        "primitive_order": [
            value.primitive_id.value for value in registry.get_primitive_contracts()
        ],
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


def _attested():
    return _artifact_module().attest_registry_artifact(
        ARTIFACT_IDENTITY,
        primitive_ids=PRIMITIVE_IDS,
        registry_binding=_binding(),
    )


def _consume(value: object):
    return _consumer_module().consume_attested_registry_artifact(value)


def test_consumer_rejects_primitive_string_only_input() -> None:
    with pytest.raises((TypeError, ValueError)):
        _consume(PRIMITIVE_IDS)
    with pytest.raises((TypeError, ValueError)):
        _consume({"primitive_ids": PRIMITIVE_IDS})


def test_consumer_rejects_missing_registry_attestation() -> None:
    with pytest.raises((TypeError, ValueError)):
        _consume(None)
    with pytest.raises(TypeError):
        _consumer_module().consume_attested_registry_artifact()


def test_consumer_rejects_stale_registry_version() -> None:
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _consume(replace(_attested(), registry_version=2))


def test_consumer_rejects_wrong_registry_authority_identity() -> None:
    malformed = replace(
        _attested(), registry_authority_identity="sha256:" + "1" * 64
    )
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _consume(malformed)


def test_consumer_rejects_wrong_primitive_inventory_identity() -> None:
    malformed = replace(
        _attested(), primitive_inventory_identity="sha256:" + "2" * 64
    )
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _consume(malformed)


def test_consumer_rejects_altered_resolved_contract_object() -> None:
    attested = _attested()
    copied = tuple(replace(contract) for contract in attested.resolved_contracts)
    assert copied == attested.resolved_contracts
    assert all(
        left is not right
        for left, right in zip(copied, attested.resolved_contracts, strict=True)
    )
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _consume(replace(attested, resolved_contracts=copied))


def test_consumer_context_preserves_canonical_contract_identity() -> None:
    registry = _registry()
    context = _consume(_attested())
    assert all(
        contract is registry.get_primitive_contract(primitive_id)
        for primitive_id, contract in zip(
            context.primitive_ids, context.contracts, strict=True
        )
    )


def test_consumer_context_is_deterministic_and_immutable() -> None:
    attested = _attested()
    left = _consume(attested)
    right = _consume(attested)
    assert left == right
    assert left is not right
    assert is_dataclass(left)
    assert left.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(left)) == (
        "artifact_identity",
        "attestation_identity",
        "registry_version",
        "registry_authority_identity",
        "primitive_inventory_identity",
        "primitive_ids",
        "contracts",
    )
    assert type(left.primitive_ids) is tuple
    assert type(left.contracts) is tuple
    with pytest.raises(FrozenInstanceError):
        left.registry_version = 2


def test_consumer_rejects_tampered_attestation_identity() -> None:
    malformed = replace(
        _attested(),
        attestation_identity="sha256:" + "3" * 64,
    )

    with pytest.raises(ValueError, match="attestation identity"):
        _consume(malformed)
