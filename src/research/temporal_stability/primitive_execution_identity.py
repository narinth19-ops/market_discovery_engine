"""Public deterministic identity boundary for primitive execution."""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from enum import Enum
import hashlib
import json

from .primitive_contract_domain import PrimitiveId
from .primitive_runtime_dispatch import RuntimeImplementation


__all__ = (
    "get_execution_input_identity",
    "get_execution_output_identity",
    "get_execution_carrier_identity",
    "get_runtime_implementation_identity",
    "get_execution_trace_identity",
)


def _project(value: object) -> object:
    if isinstance(value, Enum):
        return value.value

    if is_dataclass(value):
        return (
            type(value).__name__,
            tuple(
                (
                    field.name,
                    _project(getattr(value, field.name)),
                )
                for field in fields(value)
            ),
        )

    if type(value) is tuple:
        return tuple(
            _project(item)
            for item in value
        )

    if type(value) in (str, int, bool, bytes) or value is None:
        return value.hex() if type(value) is bytes else value

    raise TypeError(
        "identity value cannot be canonically projected"
    )


def _identity(preimage: object) -> str:
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def get_execution_input_identity(
    primitive_id: PrimitiveId,
    inputs: tuple[object, ...],
) -> str:
    if type(primitive_id) is not PrimitiveId:
        raise TypeError(
            "primitive_id must be an exact PrimitiveId"
        )

    if type(inputs) is not tuple:
        raise TypeError(
            "inputs must be an exact tuple"
        )

    return _identity(
        {
            "primitive_id": primitive_id.value,
            "inputs": _project(inputs),
        }
    )


def get_execution_output_identity(
    primitive_id: PrimitiveId,
    output: object,
) -> str:
    if type(primitive_id) is not PrimitiveId:
        raise TypeError(
            "primitive_id must be an exact PrimitiveId"
        )

    return _identity(
        {
            "primitive_id": primitive_id.value,
            "output": _project(output),
        }
    )


def get_execution_carrier_identity(
    carrier: object,
) -> str:
    if not is_dataclass(carrier) or isinstance(carrier, type):
        raise TypeError(
            "carrier must be a dataclass instance"
        )

    return _identity(
        _project(carrier)
    )


def get_runtime_implementation_identity(
    implementation: RuntimeImplementation,
) -> str:
    if type(implementation) is not RuntimeImplementation:
        raise TypeError(
            "implementation must be an exact RuntimeImplementation"
        )

    return _identity(
        {
            "primitive_id": implementation.primitive_id.value,
            "implementation_id": implementation.implementation_id,
            "implementation_version": (
                implementation.implementation_version
            ),
        }
    )


def get_execution_trace_identity(
    *,
    primitive_id: PrimitiveId,
    input_identity: str,
    output_identity: str,
    contract_identity: str,
    dispatch_identity: str,
    implementation_identity: str,
    result_identity: str,
    audit_identity: str,
    validation_stage_sequence: tuple[str, ...],
) -> str:
    if type(primitive_id) is not PrimitiveId:
        raise TypeError(
            "primitive_id must be an exact PrimitiveId"
        )

    if type(validation_stage_sequence) is not tuple:
        raise TypeError(
            "validation_stage_sequence must be an exact tuple"
        )

    return _identity(
        {
            "primitive_id": primitive_id.value,
            "input_identity": input_identity,
            "output_identity": output_identity,
            "contract_identity": contract_identity,
            "dispatch_identity": dispatch_identity,
            "implementation_identity": implementation_identity,
            "result_identity": result_identity,
            "audit_identity": audit_identity,
            "validation_stage_sequence": validation_stage_sequence,
        }
    )
