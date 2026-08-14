from __future__ import annotations

from dataclasses import FrozenInstanceError
import importlib

import pytest

from src.research.temporal_stability.primitive_contract_domain import (
    PrimitiveId,
)


MODULE = (
    "src.research.temporal_stability."
    "primitive_execution_identity"
)

PUBLIC_API = (
    "get_execution_input_identity",
    "get_execution_output_identity",
    "get_execution_carrier_identity",
    "get_runtime_implementation_identity",
    "get_execution_trace_identity",
)

IDENTITY = "sha256:" + "1" * 64


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"execution identity boundary is missing: {error}"
        )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_public_identity_module_exists_before_green() -> None:
    _module()


def test_input_identity_contract_is_public_boundary() -> None:
    module = _module()
    values = importlib.import_module(
        "src.research.temporal_stability.execution_values"
    )

    inputs = (
        values.IntegerValue(2),
        values.IntegerValue(3),
    )

    assert module.get_execution_input_identity(
        PrimitiveId.INTEGER_ADD,
        inputs,
    ) == module.get_execution_input_identity(
        PrimitiveId.INTEGER_ADD,
        inputs,
    )


def test_output_identity_contract_is_deterministic() -> None:
    module = _module()
    values = importlib.import_module(
        "src.research.temporal_stability.execution_values"
    )

    assert module.get_execution_output_identity(
        PrimitiveId.INTEGER_ADD,
        values.IntegerValue(5),
    ) == module.get_execution_output_identity(
        PrimitiveId.INTEGER_ADD,
        values.IntegerValue(5),
    )


def test_carrier_identity_is_frozen_carrier_identity_only() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.get_execution_carrier_identity(object())


def test_runtime_implementation_identity_is_public_boundary() -> None:
    module = _module()
    dispatch_module = importlib.import_module(
        "src.research.temporal_stability.primitive_runtime_dispatch"
    )

    implementation = dispatch_module.RuntimeImplementation(
        primitive_id=PrimitiveId.INTEGER_ADD,
        implementation_id="A7_INTEGER_ADD_V1",
        implementation_version=1,
        handler=lambda values: values,
    )

    assert module.get_runtime_implementation_identity(
        implementation
    ) == module.get_runtime_implementation_identity(
        implementation
    )


def test_trace_identity_is_public_boundary() -> None:
    module = _module()

    stages = (
        "BINDING_VALIDATED",
        "DISPATCH_VALIDATED",
        "CONTRACT_RESOLVED",
        "INPUT_VALIDATED",
        "IMPLEMENTATION_RESOLVED",
        "HANDLER_EXECUTED",
        "OUTPUT_VALIDATED",
        "RESULT_CREATED",
        "AUDIT_CREATED",
    )

    assert module.get_execution_trace_identity(
        primitive_id=PrimitiveId.INTEGER_ADD,
        input_identity=IDENTITY,
        output_identity=IDENTITY,
        contract_identity=IDENTITY,
        dispatch_identity=IDENTITY,
        implementation_identity=IDENTITY,
        result_identity=IDENTITY,
        audit_identity=IDENTITY,
        validation_stage_sequence=stages,
    ) == module.get_execution_trace_identity(
        primitive_id=PrimitiveId.INTEGER_ADD,
        input_identity=IDENTITY,
        output_identity=IDENTITY,
        contract_identity=IDENTITY,
        dispatch_identity=IDENTITY,
        implementation_identity=IDENTITY,
        result_identity=IDENTITY,
        audit_identity=IDENTITY,
        validation_stage_sequence=stages,
    )
