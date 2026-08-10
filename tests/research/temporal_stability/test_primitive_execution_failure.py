from __future__ import annotations

import importlib

import pytest

from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
)


MODULE = "src.research.temporal_stability.primitive_execution_failure"

PUBLIC_API = (
    "PrimitiveExecutionError",
)


def _module():
    return importlib.import_module(MODULE)


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API


def test_execution_error_is_a_value_error_and_carries_exact_a7_failure_code() -> None:
    module = _module()

    error = module.PrimitiveExecutionError(
        "field reference did not resolve",
        failure_code=A7FailureCode.PARAMETER_SCHEMA_FAILURE,
    )

    assert isinstance(error, ValueError)
    assert str(error) == "field reference did not resolve"
    assert (
        error.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_execution_error_requires_exact_a7_failure_code() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.PrimitiveExecutionError(
            "bad",
            failure_code="PARAMETER_SCHEMA_FAILURE",
        )


def test_execution_error_requires_exact_string_message_when_supplied() -> None:
    module = _module()

    for invalid in (
        None,
        1,
        True,
        b"bad",
    ):
        with pytest.raises(TypeError):
            module.PrimitiveExecutionError(
                invalid,
                failure_code=A7FailureCode.VALUE_FAILURE,
            )


def test_execution_error_defaults_message_to_failure_code_value() -> None:
    module = _module()

    error = module.PrimitiveExecutionError(
        failure_code=A7FailureCode.CONFLICT_FAILURE,
    )

    assert str(error) == "CONFLICT_FAILURE"
    assert error.args == ("CONFLICT_FAILURE",)


def test_execution_error_failure_state_is_immutable() -> None:
    module = _module()

    error = module.PrimitiveExecutionError(
        "conflict",
        failure_code=A7FailureCode.CONFLICT_FAILURE,
    )

    with pytest.raises(AttributeError):
        error.failure_code = A7FailureCode.VALUE_FAILURE

    with pytest.raises(AttributeError):
        error._failure_code = A7FailureCode.VALUE_FAILURE

    with pytest.raises(AttributeError):
        error.args = ("changed",)

    assert (
        error.failure_code
        is A7FailureCode.CONFLICT_FAILURE
    )
    assert str(error) == "conflict"


@pytest.mark.parametrize("code", tuple(A7FailureCode))
def test_every_closed_a7_failure_code_is_supported(
    code: A7FailureCode,
) -> None:
    module = _module()

    error = module.PrimitiveExecutionError(
        failure_code=code,
    )

    assert error.failure_code is code
    assert str(error) == code.value


def test_module_does_not_define_primitive_execution_or_resolution_behavior() -> None:
    module = _module()

    prohibited = (
        "execute",
        "dispatch",
        "resolve",
        "field",
        "group",
        "join",
        "resource",
        "reconciliation",
    )

    assert all(
        token not in name.lower()
        for token in prohibited
        for name in module.__all__
    )
