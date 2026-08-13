from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, is_dataclass
import importlib
import re

import pytest

from src.research.temporal_stability.primitive_contract_domain import PrimitiveId


MODULE = "src.research.temporal_stability.primitive_runtime_dispatch"
PUBLIC_API = (
    "RuntimeImplementation",
    "RuntimeDispatchRegistry",
    "build_runtime_dispatch_registry",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.4 runtime dispatch boundary is missing: {error}")


def _integer_add_handler(inputs: tuple[object, ...]) -> object:
    return inputs


def _replacement_handler(inputs: tuple[object, ...]) -> object:
    return tuple(reversed(inputs))


def _implementation(
    *,
    primitive_id: object = PrimitiveId.INTEGER_ADD,
    implementation_id: object = "A7_INTEGER_ADD_V1",
    implementation_version: object = 1,
    handler: object = _integer_add_handler,
):
    module = _module()
    return module.RuntimeImplementation(
        primitive_id=primitive_id,
        implementation_id=implementation_id,
        implementation_version=implementation_version,
        handler=handler,
    )


def _build(implementations: object | None = None, **overrides: object):
    module = _module()
    arguments = {
        "implementations": (
            (_implementation(),) if implementations is None else implementations
        ),
        "dispatch_version": 1,
    }
    arguments.update(overrides)
    return module.build_runtime_dispatch_registry(**arguments)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_runtime_implementation_is_exact_frozen_dataclass() -> None:
    implementation = _implementation()
    assert is_dataclass(implementation)
    assert implementation.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(implementation)) == (
        "primitive_id",
        "implementation_id",
        "implementation_version",
        "handler",
    )
    with pytest.raises(FrozenInstanceError):
        implementation.implementation_version = 2


@pytest.mark.parametrize(
    "overrides",
    (
        {"primitive_id": PrimitiveId.INTEGER_ADD.value},
        {"implementation_id": 1},
        {"implementation_id": ""},
        {"implementation_version": True},
        {"implementation_version": 0},
        {"implementation_version": -1},
        {"handler": None},
    ),
)
def test_runtime_implementation_rejects_invalid_fields(
    overrides: dict[str, object],
) -> None:
    with pytest.raises((TypeError, ValueError)):
        _implementation(**overrides)


def test_runtime_dispatch_registry_is_exact_frozen_dataclass() -> None:
    registry = _build()
    assert is_dataclass(registry)
    assert registry.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(registry)) == (
        "dispatch_version",
        "primitive_registry_version",
        "primitive_registry_authority_identity",
        "primitive_inventory_identity",
        "implementation_inventory_identity",
        "implementations",
    )
    assert type(registry.implementations) is tuple
    with pytest.raises(FrozenInstanceError):
        registry.dispatch_version = 2


def test_registry_rejects_mutable_duplicate_and_noncanonical_inventory() -> None:
    implementation = _implementation()
    with pytest.raises(TypeError):
        _build([implementation])
    with pytest.raises(ValueError, match="duplicate primitive"):
        _build((implementation, implementation))
    duplicate_implementation_id = _implementation(
        primitive_id=PrimitiveId.BOOLEAN_ALL,
    )
    with pytest.raises(ValueError, match="duplicate implementation"):
        _build((implementation, duplicate_implementation_id))
    reordered = (
        _implementation(primitive_id=PrimitiveId.INTEGER_ADD),
        _implementation(
            primitive_id=PrimitiveId.BOOLEAN_ALL,
            implementation_id="A7_BOOLEAN_ALL_V1",
        ),
    )
    with pytest.raises(ValueError, match="canonical order"):
        _build(reordered)


def test_registry_rejects_invalid_or_mismatched_identities() -> None:
    module = _module()
    registry = _build()
    invalid = "not-a-sha256-identity"
    with pytest.raises((TypeError, ValueError), match="identity"):
        module.RuntimeDispatchRegistry(
            registry.dispatch_version,
            registry.primitive_registry_version,
            invalid,
            registry.primitive_inventory_identity,
            registry.implementation_inventory_identity,
            registry.implementations,
        )
    with pytest.raises((TypeError, ValueError), match="authority"):
        _build(
            primitive_registry_authority_identity="sha256:" + "0" * 64,
        )


def test_implementation_inventory_identity_is_deterministic_and_stable() -> None:
    left = _build()
    right = _build(
        (
            _implementation(handler=_replacement_handler),
        )
    )
    assert left == _build()
    assert left is not _build()
    assert left.implementation_inventory_identity == (
        right.implementation_inventory_identity
    )
    assert re.fullmatch(
        r"sha256:[0-9a-f]{64}",
        left.implementation_inventory_identity,
    )
    identity = left.implementation_inventory_identity
    assert hex(id(_integer_add_handler)) not in identity
    assert repr(_integer_add_handler) not in identity


def test_initial_inventory_contains_only_integer_add() -> None:
    registry = _build()
    assert tuple(
        implementation.primitive_id
        for implementation in registry.implementations
    ) == (PrimitiveId.INTEGER_ADD,)
    assert tuple(
        implementation.implementation_id
        for implementation in registry.implementations
    ) == ("A7_INTEGER_ADD_V1",)

