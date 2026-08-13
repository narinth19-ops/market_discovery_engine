"""Immutable authority-qualified result boundary for A7 execution."""

from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from enum import Enum
import hashlib
import json
import re

from . import execution_values
from .primitive_contract_domain import PrimitiveContract, PrimitiveId


__all__ = (
    "PrimitiveExecutionResult",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_EXECUTION_VALUE_TYPES = tuple(
    getattr(execution_values, name)
    for name in execution_values.__all__
)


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


def _contract_identity(contract: PrimitiveContract) -> str:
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


@dataclass(frozen=True)
class PrimitiveExecutionResult:
    primitive_id: PrimitiveId
    output: object
    registry_version: int
    registry_authority_identity: str
    dispatch_identity: str
    contract_identity: str

    def __post_init__(self) -> None:
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be an exact PrimitiveId")
        if type(self.output) not in _EXECUTION_VALUE_TYPES:
            raise TypeError("output must be an immutable execution carrier")
        if type(self.registry_version) is not int or self.registry_version <= 0:
            raise ValueError("registry_version must be a positive integer")
        for name in (
            "registry_authority_identity",
            "dispatch_identity",
            "contract_identity",
        ):
            value = getattr(self, name)
            if type(value) is not str or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{name} must be a prefixed SHA-256 identity")
