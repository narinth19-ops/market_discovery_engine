"""RED contract for the public SourceContract identity boundary."""

from __future__ import annotations

from dataclasses import fields, is_dataclass, replace
from enum import Enum
import hashlib
import importlib
import inspect
import json
import re

import pytest

from src.research.temporal_stability.source_contract_domain import (
    SourceContract,
)
from src.research.temporal_stability.source_contract_registry import (
    get_source_contracts,
)


MODULE = (
    "src.research.temporal_stability."
    "source_contract_identity"
)

PUBLIC_API = (
    "get_source_contract_identity",
)

SHA256_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"public SourceContract identity module is missing: {error}"
        )


def _identity(contract: SourceContract) -> str:
    return _module().get_source_contract_identity(contract)


def _project(value: object) -> object:
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return tuple(
            (
                field.name,
                _project(getattr(value, field.name)),
            )
            for field in fields(value)
        )
    if type(value) is tuple:
        return tuple(_project(item) for item in value)
    return value


def _expected_identity(contract: SourceContract) -> str:
    encoded = json.dumps(
        _project(contract),
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _first_contract() -> SourceContract:
    return get_source_contracts()[0]


def test_public_module_and_api_are_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API
    assert callable(module.get_source_contract_identity)


def test_public_function_signature_is_exact() -> None:
    signature = inspect.signature(
        _module().get_source_contract_identity
    )

    assert tuple(signature.parameters) == ("contract",)
    assert signature.return_annotation in {str, "str"}


def test_accepts_every_exact_registered_contract() -> None:
    for contract in get_source_contracts():
        assert type(contract) is SourceContract
        assert SHA256_IDENTITY.fullmatch(
            _identity(contract)
        ) is not None


def test_matches_frozen_projection_and_json_algorithm() -> None:
    for contract in get_source_contracts():
        assert _identity(contract) == _expected_identity(contract)


def test_enum_values_are_projected_by_value() -> None:
    contract = _first_contract()

    changed = replace(
        contract,
        category=next(
            value
            for value in type(contract.category)
            if value is not contract.category
        ),
    )

    assert _identity(changed) == _expected_identity(changed)
    assert _identity(changed) != _identity(contract)


def test_identity_is_deterministic_across_repeated_calls() -> None:
    contract = _first_contract()

    identities = tuple(
        _identity(contract)
        for _ in range(10)
    )

    assert len(set(identities)) == 1


def test_identity_format_is_exact_lowercase_prefixed_sha256() -> None:
    for contract in get_source_contracts():
        identity = _identity(contract)

        assert type(identity) is str
        assert SHA256_IDENTITY.fullmatch(identity) is not None
        assert identity == identity.lower()


class _SourceContractSubclass(SourceContract):
    pass


def test_rejects_source_contract_subclass() -> None:
    contract = _first_contract()

    subclass = _SourceContractSubclass(
        **{
            field.name: getattr(contract, field.name)
            for field in fields(SourceContract)
        }
    )

    with pytest.raises(TypeError):
        _identity(subclass)


@pytest.mark.parametrize(
    "invalid",
    (
        object(),
        SourceContract,
        None,
        "S01",
    ),
)
def test_rejects_unrelated_and_class_objects(
    invalid: object,
) -> None:
    with pytest.raises(TypeError):
        _module().get_source_contract_identity(invalid)
