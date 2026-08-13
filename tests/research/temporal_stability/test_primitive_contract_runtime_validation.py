from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, replace
import importlib
import inspect

import pytest

from src.research.temporal_stability.execution_values import (
    BooleanValue,
    IntegerValue,
)
from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
    ExecutionTypeReference,
    PrimitiveContract,
)
from src.research.temporal_stability.primitive_contract_registry import (
    get_primitive_contract,
)
from src.research.temporal_stability.primitive_execution_failure import (
    PrimitiveExecutionError,
)


MODULE = (
    "src.research.temporal_stability."
    "primitive_contract_runtime_validation"
)

PUBLIC_API = (
    "ContractRuntimeValidator",
    "validate_inputs",
    "validate_output",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.5 contract runtime validator is missing: {error}")


def _integer_add_contract() -> PrimitiveContract:
    return get_primitive_contract("INTEGER_ADD")


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_validator_is_frozen_and_has_exact_contract_field() -> None:
    module = _module()
    contract = _integer_add_contract()
    validator = module.ContractRuntimeValidator(contract=contract)

    assert tuple(field.name for field in fields(validator)) == ("contract",)
    assert validator.contract is contract
    with pytest.raises(FrozenInstanceError):
        validator.contract = contract


def test_public_validation_owns_contract_not_primitive_id() -> None:
    module = _module()

    assert tuple(inspect.signature(module.validate_inputs).parameters) == (
        "contract",
        "inputs",
    )
    assert tuple(inspect.signature(module.validate_output).parameters) == (
        "contract",
        "output",
    )


def test_integer_add_inputs_are_validated_from_contract() -> None:
    module = _module()
    inputs = (IntegerValue(2), IntegerValue(3))

    assert module.validate_inputs(_integer_add_contract(), inputs) is inputs


def test_integer_add_rejects_boolean_substitution() -> None:
    module = _module()

    with pytest.raises(PrimitiveExecutionError) as error:
        module.validate_inputs(
            _integer_add_contract(),
            (BooleanValue(True), IntegerValue(3)),
        )

    assert error.value.failure_code is A7FailureCode.INPUT_TYPE_FAILURE


@pytest.mark.parametrize(
    "inputs",
    (
        (),
        (IntegerValue(1),),
    ),
)
def test_integer_add_cardinality_is_an_input_type_failure(
    inputs: tuple[object, ...],
) -> None:
    module = _module()

    with pytest.raises(PrimitiveExecutionError) as error:
        module.validate_inputs(_integer_add_contract(), inputs)

    assert error.value.failure_code is A7FailureCode.INPUT_TYPE_FAILURE


def test_integer_add_output_is_validated_from_contract() -> None:
    module = _module()
    output = IntegerValue(5)

    assert module.validate_output(_integer_add_contract(), output) is output


def test_integer_add_rejects_boolean_output() -> None:
    module = _module()

    with pytest.raises(PrimitiveExecutionError) as error:
        module.validate_output(
            _integer_add_contract(),
            BooleanValue(True),
        )

    assert error.value.failure_code is A7FailureCode.INPUT_TYPE_FAILURE


def _unsupported_type_reference() -> ExecutionTypeReference:
    reference = object.__new__(ExecutionTypeReference)
    object.__setattr__(reference, "constructor", object())
    object.__setattr__(reference, "execution_kind", None)
    object.__setattr__(reference, "arguments", ())
    object.__setattr__(reference, "generic_symbol", None)
    object.__setattr__(reference, "specialization", None)
    return reference


def test_unsupported_type_constructor_fails_closed() -> None:
    module = _module()
    contract = _integer_add_contract()
    malformed_input = replace(
        contract.ordered_input_contracts[0],
        accepted_types=(_unsupported_type_reference(),),
    )
    malformed_contract = replace(
        contract,
        ordered_input_contracts=(
            malformed_input,
            contract.ordered_input_contracts[1],
        ),
    )

    with pytest.raises(PrimitiveExecutionError):
        module.validate_inputs(
            malformed_contract,
            (IntegerValue(2), IntegerValue(3)),
        )


def test_validation_does_not_mutate_contract() -> None:
    module = _module()
    contract = _integer_add_contract()
    original = repr(contract)

    module.validate_inputs(contract, (IntegerValue(2), IntegerValue(3)))
    module.validate_output(contract, IntegerValue(5))

    assert repr(contract) == original
