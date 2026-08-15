"""Deterministic provenance trace for successful A7 primitive execution."""

from __future__ import annotations

from dataclasses import dataclass
import re

from .primitive_contract_domain import PrimitiveId
from .primitive_execution_identity import (
    get_execution_trace_identity,
)
from .primitive_execution_contract import (
    EXECUTION_VALIDATION_STAGE_SEQUENCE,
)


__all__ = (
    "PrimitiveExecutionTrace",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class PrimitiveExecutionTrace:
    primitive_id: PrimitiveId
    input_identity: str
    output_identity: str
    contract_identity: str
    dispatch_identity: str
    implementation_identity: str
    result_identity: str
    audit_identity: str
    validation_stage_sequence: tuple[str, ...]
    trace_identity: str

    def __post_init__(self) -> None:
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be an exact PrimitiveId")
        for name in (
            "input_identity",
            "output_identity",
            "contract_identity",
            "dispatch_identity",
            "implementation_identity",
            "result_identity",
            "audit_identity",
            "trace_identity",
        ):
            value = getattr(self, name)
            if type(value) is not str or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{name} must be a prefixed SHA-256 identity")
        if type(self.validation_stage_sequence) is not tuple:
            raise TypeError("validation_stage_sequence must be an exact tuple")
        if any(
            type(value) is not str
            for value in self.validation_stage_sequence
        ):
            raise TypeError(
                "validation_stage_sequence must contain exact strings"
            )
        if self.validation_stage_sequence != EXECUTION_VALIDATION_STAGE_SEQUENCE:
            raise ValueError("validation_stage_sequence is not canonical")
        expected_identity = get_execution_trace_identity(
            primitive_id=self.primitive_id,
            input_identity=self.input_identity,
            output_identity=self.output_identity,
            contract_identity=self.contract_identity,
            dispatch_identity=self.dispatch_identity,
            implementation_identity=self.implementation_identity,
            result_identity=self.result_identity,
            audit_identity=self.audit_identity,
            validation_stage_sequence=self.validation_stage_sequence,
        )
        if self.trace_identity != expected_identity:
            raise ValueError("trace_identity does not match trace provenance")
