"""RED contract for the public PrimitiveContract identity boundary."""

from __future__ import annotations

from dataclasses import fields, is_dataclass, replace
from enum import Enum
import hashlib
import importlib
import inspect
import json
import re

import pytest

from src.research.temporal_stability.primitive_contract_domain import (
    DeterminismClass,
    PrimitiveContract,
    SemanticFamily,
)
from src.research.temporal_stability.primitive_contract_registry import (
    get_primitive_contracts,
)
from src.research.temporal_stability.primitive_execution_result import (
    _contract_identity,
)


MODULE = "src.research.temporal_stability.primitive_contract_identity"
PUBLIC_API = ("get_primitive_contract_identity",)
SHA256_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"P1 public PrimitiveContract identity module is missing: {error}")


def _identity(contract: PrimitiveContract) -> str:
    return _module().get_primitive_contract_identity(contract)


def _project(value: object) -> object:
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return tuple(
            (field.name, _project(getattr(value, field.name)))
            for field in fields(value)
        )
    if type(value) is tuple:
        return tuple(_project(item) for item in value)
    return value


def _expected_identity(contract: PrimitiveContract) -> str:
    encoded = json.dumps(
        _project(contract),
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _first_contract() -> PrimitiveContract:
    return get_primitive_contracts()[0]


def test_public_module_and_api_are_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API
    assert callable(module.get_primitive_contract_identity)


def test_public_function_signature_is_exact() -> None:
    signature = inspect.signature(_module().get_primitive_contract_identity)

    assert tuple(signature.parameters) == ("contract",)
    parameter = signature.parameters["contract"]
    assert parameter.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    assert parameter.default is inspect.Parameter.empty
    assert signature.return_annotation in {str, "str"}


def test_accepts_every_exact_registered_contract() -> None:
    for contract in get_primitive_contracts():
        assert type(contract) is PrimitiveContract
        assert SHA256_IDENTITY.fullmatch(_identity(contract)) is not None


class _PrimitiveContractSubclass(PrimitiveContract):
    pass


def test_rejects_primitive_contract_subclass() -> None:
    contract = _first_contract()
    subclass = _PrimitiveContractSubclass(
        **{
            field.name: getattr(contract, field.name)
            for field in fields(PrimitiveContract)
        }
    )

    with pytest.raises(TypeError):
        _identity(subclass)


@pytest.mark.parametrize("invalid", (object(), PrimitiveContract, None, "INTEGER_ADD"))
def test_rejects_unrelated_and_class_objects(invalid: object) -> None:
    with pytest.raises(TypeError):
        _module().get_primitive_contract_identity(invalid)


def test_is_compatible_with_existing_a7_identity_for_every_contract() -> None:
    for contract in get_primitive_contracts():
        assert _identity(contract) == _contract_identity(contract)


def test_matches_frozen_projection_and_json_algorithm() -> None:
    for contract in get_primitive_contracts():
        assert _identity(contract) == _expected_identity(contract)


def test_enum_values_are_projected_by_value() -> None:
    contract = _first_contract()
    replacement = next(
        value
        for value in SemanticFamily
        if value is not contract.semantic_family
    )
    changed = replace(contract, semantic_family=replacement)

    assert _identity(changed) == _expected_identity(changed)
    assert _identity(changed) != _identity(contract)


def test_nested_enum_value_changes_identity() -> None:
    contract = _first_contract()
    replacement = next(
        value
        for value in DeterminismClass
        if value is not contract.determinism
    )
    changed = replace(contract, determinism=replacement)

    assert _identity(changed) == _expected_identity(changed)
    assert _identity(changed) != _identity(contract)


def test_tuple_order_is_preserved_and_identity_sensitive() -> None:
    contract = next(
        value
        for value in get_primitive_contracts()
        if len(value.invariants) > 1
    )
    changed = replace(contract, invariants=tuple(reversed(contract.invariants)))

    assert changed.invariants != contract.invariants
    assert _identity(changed) == _expected_identity(changed)
    assert _identity(changed) != _identity(contract)


def test_declared_dataclass_field_order_is_identity_authoritative() -> None:
    contract = _first_contract()
    declared_projection = _project(contract)
    assert type(declared_projection) is tuple
    reversed_projection = tuple(reversed(declared_projection))
    reversed_encoded = json.dumps(
        reversed_projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    reversed_identity = "sha256:" + hashlib.sha256(reversed_encoded).hexdigest()

    assert _identity(contract) == _expected_identity(contract)
    assert _identity(contract) != reversed_identity


def test_identity_is_deterministic_across_repeated_calls() -> None:
    contract = _first_contract()

    identities = tuple(_identity(contract) for _ in range(10))
    assert len(set(identities)) == 1


def test_identity_format_is_exact_lowercase_prefixed_sha256() -> None:
    for contract in get_primitive_contracts():
        identity = _identity(contract)
        assert type(identity) is str
        assert SHA256_IDENTITY.fullmatch(identity) is not None
        assert identity == identity.lower()


def test_unicode_serialization_uses_utf8_without_ascii_escaping() -> None:
    contract = _first_contract()
    changed = replace(contract, invariants=("ข้อกำหนด",))
    projection = _project(changed)
    utf8 = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    escaped = json.dumps(
        projection,
        ensure_ascii=True,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    assert "ข้อกำหนด".encode("utf-8") in utf8
    assert _identity(changed) == "sha256:" + hashlib.sha256(utf8).hexdigest()
    assert _identity(changed) != "sha256:" + hashlib.sha256(escaped).hexdigest()


def test_public_boundary_has_no_registry_lookup_or_external_inputs() -> None:
    signature = inspect.signature(_module().get_primitive_contract_identity)
    assert set(signature.parameters) == {"contract"}
    prohibited = {
        "primitive_id",
        "registry",
        "path",
        "filesystem",
        "environment",
        "timestamp",
        "process",
        "object_id",
    }
    assert prohibited.isdisjoint(signature.parameters)


def test_implementation_uses_no_repr_object_id_time_environment_or_filesystem() -> None:
    source = inspect.getsource(_module())
    prohibited_fragments = (
        "repr(",
        "id(",
        "time.time",
        "datetime.now",
        "os.environ",
        "getenv(",
        "Path(",
        "open(",
        "get_primitive_contract(",
        "get_primitive_contracts(",
    )

    assert all(fragment not in source for fragment in prohibited_fragments)


def test_nonfinite_value_has_no_serialization_fallback() -> None:
    contract = _first_contract()
    corrupted = object.__new__(PrimitiveContract)
    for field in fields(contract):
        object.__setattr__(corrupted, field.name, getattr(contract, field.name))
    object.__setattr__(corrupted, "invariants", (float("nan"),))

    with pytest.raises(ValueError):
        _identity(corrupted)


@pytest.mark.parametrize(
    "unsupported",
    (
        ["mutable"],
        {"mapping": "value"},
        {"unordered"},
        object(),
    ),
)
def test_unsupported_projection_carriers_have_no_fallback(
    unsupported: object,
) -> None:
    contract = _first_contract()
    corrupted = object.__new__(PrimitiveContract)
    for field in fields(contract):
        object.__setattr__(corrupted, field.name, getattr(contract, field.name))
    object.__setattr__(corrupted, "invariants", (unsupported,))

    with pytest.raises((TypeError, ValueError)):
        _identity(corrupted)
