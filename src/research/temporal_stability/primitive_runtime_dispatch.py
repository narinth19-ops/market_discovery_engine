"""Deterministic implementation dispatch boundary for A7 primitives."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import hashlib
import json
import re
from typing import TypeAlias

from .execution_values import IntegerValue
from .primitive_contract_domain import A7FailureCode, PrimitiveId
from .primitive_contract_registry import (
    get_primitive_contract_authority_identity,
    get_primitive_registry_version,
)
from .primitive_execution_failure import PrimitiveExecutionError


__all__ = (
    "RuntimeImplementation",
    "RuntimeDispatchRegistry",
    "build_runtime_dispatch_registry",
)


ExecutionHandler: TypeAlias = Callable[[tuple[object, ...]], object]
_IDENTITY = re.compile(r"^sha256:[0-9a-f]{64}$")


def _execute_integer_add(inputs: tuple[object, ...]) -> IntegerValue:
    if type(inputs) is not tuple:
        raise TypeError("inputs must be an exact tuple")
    if len(inputs) != 2:
        raise PrimitiveExecutionError(
            failure_code=A7FailureCode.CARDINALITY_FAILURE
        )
    if any(type(value) is not IntegerValue for value in inputs):
        raise PrimitiveExecutionError(
            failure_code=A7FailureCode.INPUT_TYPE_FAILURE
        )
    return IntegerValue(inputs[0].value + inputs[1].value)


@dataclass(frozen=True)
class RuntimeImplementation:
    primitive_id: PrimitiveId
    implementation_id: str
    implementation_version: int
    handler: ExecutionHandler

    def __post_init__(self) -> None:
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be an exact PrimitiveId")
        if type(self.implementation_id) is not str:
            raise TypeError("implementation_id must be an exact string")
        if not self.implementation_id:
            raise ValueError("implementation_id must be nonempty")
        if (
            type(self.implementation_version) is not int
            or self.implementation_version <= 0
        ):
            raise ValueError("implementation_version must be a positive integer")
        if not callable(self.handler):
            raise TypeError("handler must be callable")


@dataclass(frozen=True)
class RuntimeDispatchRegistry:
    dispatch_version: int
    primitive_registry_version: int
    primitive_registry_authority_identity: str
    primitive_inventory_identity: str
    implementation_inventory_identity: str
    implementations: tuple[RuntimeImplementation, ...]

    def __post_init__(self) -> None:
        if type(self.dispatch_version) is not int or self.dispatch_version <= 0:
            raise ValueError("dispatch_version must be a positive integer")
        if (
            type(self.primitive_registry_version) is not int
            or self.primitive_registry_version <= 0
        ):
            raise ValueError("primitive_registry_version must be a positive integer")
        for name in (
            "primitive_registry_authority_identity",
            "primitive_inventory_identity",
            "implementation_inventory_identity",
        ):
            value = getattr(self, name)
            if type(value) is not str or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{name} must be a prefixed SHA-256 identity")
        if type(self.implementations) is not tuple:
            raise TypeError("implementations must be an exact tuple")
        if any(
            type(value) is not RuntimeImplementation
            for value in self.implementations
        ):
            raise TypeError(
                "implementations must contain exact RuntimeImplementation values"
            )


def _primitive_inventory_identity() -> str:
    preimage = {
        "primitive_registry_version": get_primitive_registry_version(),
        "registry_authority_identity": (
            get_primitive_contract_authority_identity()
        ),
        "primitive_order": [value.value for value in PrimitiveId],
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _implementation_inventory_identity(
    *,
    dispatch_version: int,
    primitive_registry_version: int,
    primitive_registry_authority_identity: str,
    primitive_inventory_identity: str,
    implementations: tuple[RuntimeImplementation, ...],
) -> str:
    preimage = {
        "dispatch_version": dispatch_version,
        "primitive_registry_version": primitive_registry_version,
        "primitive_registry_authority_identity": (
            primitive_registry_authority_identity
        ),
        "primitive_inventory_identity": primitive_inventory_identity,
        "implementations": [
            {
                "primitive_id": value.primitive_id.value,
                "implementation_id": value.implementation_id,
                "implementation_version": value.implementation_version,
            }
            for value in implementations
        ],
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def build_runtime_dispatch_registry(
    implementations: tuple[RuntimeImplementation, ...],
    *,
    dispatch_version: int,
    primitive_registry_version: int | None = None,
    primitive_registry_authority_identity: str | None = None,
    primitive_inventory_identity: str | None = None,
) -> RuntimeDispatchRegistry:
    if type(implementations) is not tuple:
        raise TypeError("implementations must be an exact tuple")
    if any(type(value) is not RuntimeImplementation for value in implementations):
        raise TypeError(
            "implementations must contain exact RuntimeImplementation values"
        )
    primitive_ids = tuple(value.primitive_id for value in implementations)
    implementation_ids = tuple(
        value.implementation_id for value in implementations
    )
    if len(set(primitive_ids)) != len(primitive_ids):
        raise ValueError("duplicate primitive identifiers")
    if len(set(implementation_ids)) != len(implementation_ids):
        raise ValueError("duplicate implementation identifiers")
    canonical_order = {value: ordinal for ordinal, value in enumerate(PrimitiveId)}
    if primitive_ids != tuple(sorted(primitive_ids, key=canonical_order.__getitem__)):
        raise ValueError("implementations are not in canonical order")

    expected_registry_version = get_primitive_registry_version()
    if primitive_registry_version is None:
        primitive_registry_version = expected_registry_version
    if (
        type(primitive_registry_version) is not int
        or primitive_registry_version != expected_registry_version
    ):
        raise ValueError("primitive registry version mismatch")

    expected_authority = get_primitive_contract_authority_identity()
    if primitive_registry_authority_identity is None:
        primitive_registry_authority_identity = expected_authority
    if primitive_registry_authority_identity != expected_authority:
        raise ValueError("primitive registry authority identity mismatch")

    expected_inventory = _primitive_inventory_identity()
    if primitive_inventory_identity is None:
        primitive_inventory_identity = expected_inventory
    if primitive_inventory_identity != expected_inventory:
        raise ValueError("primitive inventory identity mismatch")

    identity = _implementation_inventory_identity(
        dispatch_version=dispatch_version,
        primitive_registry_version=primitive_registry_version,
        primitive_registry_authority_identity=(
            primitive_registry_authority_identity
        ),
        primitive_inventory_identity=primitive_inventory_identity,
        implementations=implementations,
    )
    return RuntimeDispatchRegistry(
        dispatch_version=dispatch_version,
        primitive_registry_version=primitive_registry_version,
        primitive_registry_authority_identity=(
            primitive_registry_authority_identity
        ),
        primitive_inventory_identity=primitive_inventory_identity,
        implementation_inventory_identity=identity,
        implementations=implementations,
    )


_INITIAL_IMPLEMENTATIONS = (
    RuntimeImplementation(
        primitive_id=PrimitiveId.INTEGER_ADD,
        implementation_id="A7_INTEGER_ADD_V1",
        implementation_version=1,
        handler=_execute_integer_add,
    ),
)
