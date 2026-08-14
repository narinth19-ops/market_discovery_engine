"""Immutable authority-qualified result boundary for A7 execution."""

from __future__ import annotations

from dataclasses import dataclass
import re

from . import execution_values
from .primitive_contract_domain import PrimitiveContract, PrimitiveId
from .primitive_contract_identity import get_primitive_contract_identity


__all__ = (
    "PrimitiveExecutionResult",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_EXECUTION_VALUE_TYPES = tuple(
    getattr(execution_values, name)
    for name in execution_values.__all__
)


def _contract_identity(contract: PrimitiveContract) -> str:
    return get_primitive_contract_identity(contract)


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
