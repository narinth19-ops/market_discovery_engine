"""Contract-owned runtime validation for A7 primitive execution."""

from __future__ import annotations

from dataclasses import dataclass

from .execution_values import IntegerValue
from .primitive_contract_domain import (
    A7FailureCode,
    ExecutionTypeReference,
    ExecutionValueKind,
    PrimitiveContract,
    TypeConstructor,
)
from .primitive_execution_failure import PrimitiveExecutionError


__all__ = (
    "ContractRuntimeValidator",
    "validate_inputs",
    "validate_output",
)


def _input_type_failure() -> PrimitiveExecutionError:
    return PrimitiveExecutionError(
        failure_code=A7FailureCode.INPUT_TYPE_FAILURE
    )


def _matches_type_reference(
    value: object,
    reference: ExecutionTypeReference,
) -> bool:
    if type(reference) is not ExecutionTypeReference:
        return False
    if (
        reference.constructor is TypeConstructor.EXACT
        and reference.execution_kind is ExecutionValueKind.INTEGER
        and reference.arguments == ()
        and reference.generic_symbol is None
        and reference.specialization is None
    ):
        return type(value) is IntegerValue
    return False


@dataclass(frozen=True)
class ContractRuntimeValidator:
    contract: PrimitiveContract

    def __post_init__(self) -> None:
        if type(self.contract) is not PrimitiveContract:
            raise TypeError("contract must be an exact PrimitiveContract")


def validate_inputs(
    contract: PrimitiveContract,
    inputs: tuple[object, ...],
) -> tuple[object, ...]:
    validator = ContractRuntimeValidator(contract=contract)
    if type(inputs) is not tuple:
        raise _input_type_failure()

    input_contracts = validator.contract.ordered_input_contracts
    if len(inputs) != len(input_contracts):
        raise _input_type_failure()

    for value, input_contract in zip(inputs, input_contracts, strict=True):
        if (
            input_contract.variadic
            or input_contract.minimum_arity != 1
            or input_contract.maximum_arity != 1
        ):
            raise _input_type_failure()
        if not any(
            _matches_type_reference(value, reference)
            for reference in input_contract.accepted_types
        ):
            raise _input_type_failure()

    return inputs


def validate_output(
    contract: PrimitiveContract,
    output: object,
) -> object:
    validator = ContractRuntimeValidator(contract=contract)
    if not _matches_type_reference(
        output,
        validator.contract.output_contract.output_type,
    ):
        raise _input_type_failure()
    return output
