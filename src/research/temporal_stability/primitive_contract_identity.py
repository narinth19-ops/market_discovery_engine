"""Public deterministic identity boundary for ``PrimitiveContract``."""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from enum import Enum
import hashlib
import json

from .primitive_contract_domain import PrimitiveContract


__all__ = (
    "get_primitive_contract_identity",
)


def _project(value: object) -> object:
    if isinstance(value, Enum):
        return _project(value.value)
    if is_dataclass(value) and not isinstance(value, type):
        return tuple(
            (field.name, _project(getattr(value, field.name)))
            for field in fields(value)
        )
    if type(value) is tuple:
        return tuple(_project(item) for item in value)
    if value is None or type(value) in {bool, int, float, str}:
        return value
    raise TypeError("PrimitiveContract projection contains an unsupported value")


def get_primitive_contract_identity(contract: PrimitiveContract) -> str:
    """Return the canonical identity of an exact ``PrimitiveContract``."""

    if type(contract) is not PrimitiveContract:
        raise TypeError("contract must be an exact PrimitiveContract")
    projection = tuple(
        (field.name, _project(getattr(contract, field.name)))
        for field in fields(contract)
    )
    encoded = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()
