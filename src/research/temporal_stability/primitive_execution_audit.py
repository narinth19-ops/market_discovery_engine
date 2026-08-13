"""Immutable execution-path evidence for A7 primitive execution."""

from __future__ import annotations

from dataclasses import dataclass
import re

from .primitive_contract_domain import PrimitiveId


__all__ = (
    "PrimitiveExecutionAudit",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class PrimitiveExecutionAudit:
    primitive_id: PrimitiveId
    registry_authority_identity: str
    dispatch_identity: str
    contract_identity: str
    input_validation_completed: bool
    output_validation_completed: bool

    def __post_init__(self) -> None:
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be an exact PrimitiveId")
        for name in (
            "registry_authority_identity",
            "dispatch_identity",
            "contract_identity",
        ):
            value = getattr(self, name)
            if type(value) is not str or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{name} must be a prefixed SHA-256 identity")
        for name in (
            "input_validation_completed",
            "output_validation_completed",
        ):
            if type(getattr(self, name)) is not bool:
                raise TypeError(f"{name} must be an exact bool")
