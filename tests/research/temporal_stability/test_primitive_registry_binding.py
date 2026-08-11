from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, is_dataclass
import hashlib
import importlib
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
AUTHORITY = ROOT / (
    "results/generation_2_temporal_stability_reconciliation_semantics_closure_r5_ff5c553_1b8ed232/"
    "closed_primitive_contracts.json"
)
AUTHORITY_SHA256 = "3ae17514ef4f080825bd588086d487f12ca5684967a4be31707e12aae991e8c3"
REGISTRY_AUTHORITY_IDENTITY = f"sha256:{AUTHORITY_SHA256}"


def _authority() -> dict[str, object]:
    raw = AUTHORITY.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == AUTHORITY_SHA256
    return json.loads(raw)


def _registry():
    return importlib.import_module(
        "src.research.temporal_stability.primitive_contract_registry"
    )


def _binding_module():
    try:
        return importlib.import_module(
            "src.research.temporal_stability.primitive_registry_binding"
        )
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.2 registry consumer boundary is missing: {error}")


def _primitive_order() -> tuple[str, ...]:
    return tuple(_authority()["primitive_order"])


def _inventory_identity() -> str:
    preimage = {
        "primitive_registry_version": _authority()["primitive_registry_version"],
        "registry_authority_identity": REGISTRY_AUTHORITY_IDENTITY,
        "primitive_order": list(_primitive_order()),
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _bind(
    primitive_ids: tuple[str, ...] | None = None,
    *,
    registry_version: int | None = None,
    registry_authority_identity: str | None = None,
    primitive_inventory_identity: str | None = None,
):
    module = _binding_module()
    return module.bind_primitive_registry(
        _primitive_order() if primitive_ids is None else primitive_ids,
        registry_version=(
            _authority()["primitive_registry_version"]
            if registry_version is None
            else registry_version
        ),
        registry_authority_identity=(
            REGISTRY_AUTHORITY_IDENTITY
            if registry_authority_identity is None
            else registry_authority_identity
        ),
        primitive_inventory_identity=(
            _inventory_identity()
            if primitive_inventory_identity is None
            else primitive_inventory_identity
        ),
    )


def test_binding_resolves_every_identifier_through_the_canonical_registry() -> None:
    registry = _registry()
    binding = _bind()
    assert binding.primitive_ids == _primitive_order()
    assert binding.contracts == tuple(
        registry.get_primitive_contract(primitive_id)
        for primitive_id in _primitive_order()
    )
    assert all(
        observed is registry.get_primitive_contract(primitive_id)
        for primitive_id, observed in zip(
            binding.primitive_ids, binding.contracts, strict=True
        )
    )


def test_binding_rejects_an_unknown_primitive_identifier() -> None:
    with pytest.raises((KeyError, ValueError)):
        _bind(("BOOLEAN_ALL", "UNKNOWN_PRIMITIVE"))


def test_binding_carries_and_enforces_the_registry_version() -> None:
    binding = _bind()
    assert binding.registry_version == _authority()["primitive_registry_version"] == 1
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _bind(registry_version=2)


def test_binding_carries_and_enforces_the_registry_authority_identity() -> None:
    binding = _bind()
    assert binding.registry_authority_identity == REGISTRY_AUTHORITY_IDENTITY
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _bind(registry_authority_identity="sha256:" + "0" * 64)


def test_binding_carries_and_enforces_the_ordered_inventory_identity() -> None:
    binding = _bind()
    assert binding.primitive_inventory_identity == _inventory_identity()
    reordered = (_primitive_order()[1], _primitive_order()[0], *_primitive_order()[2:])
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _bind(reordered)


def test_parameter_resolution_is_owned_by_the_resolved_contract() -> None:
    registry = _registry()
    binding = _bind(("CLASSIFY_DUPLICATE_GROUPS",))
    contract = binding.contracts[0]
    canonical = registry.get_primitive_contract("CLASSIFY_DUPLICATE_GROUPS")
    assert contract is canonical
    assert binding.parameters == (canonical.ordered_parameters,)
    assert tuple(value.name for value in binding.parameters[0]) == (
        "comparison_fields",
        "key_fields",
        "signed_zero_policy",
    )


def test_structured_types_are_owned_by_the_resolved_contract() -> None:
    registry = _registry()
    binding = _bind(("JSON_POINTER_GET", "GROUP_TABLE"))
    expected = tuple(
        registry.get_primitive_contract(value) for value in binding.primitive_ids
    )
    assert binding.input_contracts == tuple(
        value.ordered_input_contracts for value in expected
    )
    assert binding.output_contracts == tuple(value.output_contract for value in expected)
    assert binding.input_contracts[0][0].accepted_types[0].canonical_expression == (
        "CLOSED_UNION<JSON_NULL,JSON_BOOLEAN,JSON_INTEGER,JSON_BINARY64,"
        "JSON_STRING,JSON_ARRAY,JSON_OBJECT,VALIDATED_EXTERNAL_ATTESTATION>"
    )
    assert binding.output_contracts[0].output_type.canonical_expression == "EXPECTED_TYPE"


def test_local_primitive_string_only_binding_is_rejected() -> None:
    module = _binding_module()
    with pytest.raises(TypeError):
        module.bind_primitive_registry(("BOOLEAN_ALL",))
    with pytest.raises((TypeError, ValueError)):
        module.bind_primitive_registry(
            {"primitive_ids": ("BOOLEAN_ALL",)}
        )


@pytest.mark.parametrize(
    "field,replacement",
    (
        ("registry_version", 2),
        ("registry_authority_identity", "sha256:" + "1" * 64),
        ("primitive_inventory_identity", "sha256:" + "2" * 64),
    ),
)
def test_binding_fails_closed_on_every_registry_identity_mismatch(
    field: str, replacement: object,
) -> None:
    arguments = {
        "registry_version": _authority()["primitive_registry_version"],
        "registry_authority_identity": REGISTRY_AUTHORITY_IDENTITY,
        "primitive_inventory_identity": _inventory_identity(),
    }
    arguments[field] = replacement
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _bind(**arguments)


def test_binding_identity_resolution_is_deterministic_and_immutable() -> None:
    left = _bind(("COMPARE_SCALAR", "COUNT_ROWS"))
    right = _bind(("COMPARE_SCALAR", "COUNT_ROWS"))
    assert type(left) is type(right)
    assert left == right
    assert left is not right
    assert is_dataclass(left)
    assert left.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(left)) == (
        "registry_version",
        "registry_authority_identity",
        "primitive_inventory_identity",
        "primitive_ids",
        "contracts",
        "parameters",
        "input_contracts",
        "output_contracts",
    )
    with pytest.raises(FrozenInstanceError):
        left.registry_version = 2
