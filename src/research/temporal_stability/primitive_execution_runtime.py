"""Fail-closed runtime execution boundary for A7 primitives."""

from __future__ import annotations

from dataclasses import dataclass

from .execution_values import (
    IntegerValue,
)
from .primitive_contract_domain import (
    A7FailureCode,
    PrimitiveId,
)
from .primitive_execution_failure import (
    PrimitiveExecutionError,
)
from .primitive_registry_binding import (
    PrimitiveRegistryBinding,
)


__all__ = (
    "PrimitiveExecutionRuntime",
    "execute_primitive",
)


@dataclass(frozen=True)
class PrimitiveExecutionRuntime:
    binding: PrimitiveRegistryBinding

    def __post_init__(self) -> None:
        if type(self.binding) is not PrimitiveRegistryBinding:
            raise TypeError(
                "binding must be an exact PrimitiveRegistryBinding"
            )


def _execute_integer_add(
    inputs: tuple[object, ...],
) -> IntegerValue:
    if type(inputs) is not tuple:
        raise TypeError(
            "inputs must be an exact tuple"
        )

    if len(inputs) != 2:
        raise PrimitiveExecutionError(
            failure_code=A7FailureCode.CARDINALITY_FAILURE
        )

    if any(
        type(value) is not IntegerValue
        for value in inputs
    ):
        raise PrimitiveExecutionError(
            failure_code=A7FailureCode.INPUT_TYPE_FAILURE
        )

    return IntegerValue(
        inputs[0].value + inputs[1].value
    )


def execute_primitive(
    primitive_id: PrimitiveId,
    inputs: tuple[object, ...],
    *,
    binding: PrimitiveRegistryBinding,
) -> object:
    if type(binding) is not PrimitiveRegistryBinding:
        raise TypeError(
            "binding must be an exact PrimitiveRegistryBinding"
        )

    if type(primitive_id) is not PrimitiveId:
        raise TypeError(
            "primitive_id must be an exact PrimitiveId"
        )

    if primitive_id.value not in binding.primitive_ids:
        raise PrimitiveExecutionError(
            failure_code=A7FailureCode.CONTRACT_UNAVAILABLE
        )

    if primitive_id is PrimitiveId.INTEGER_ADD:
        return _execute_integer_add(inputs)

    raise PrimitiveExecutionError(
        failure_code=A7FailureCode.CONTRACT_UNAVAILABLE
    )
