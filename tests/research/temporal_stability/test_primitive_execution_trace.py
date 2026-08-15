from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
import importlib

import pytest

from src.research.temporal_stability.primitive_contract_domain import PrimitiveId
from src.research.temporal_stability.primitive_execution_identity import (
    get_execution_input_identity,
    get_execution_output_identity,
    get_execution_trace_identity,
    get_runtime_implementation_identity,
)


MODULE = "src.research.temporal_stability.primitive_execution_trace"
PUBLIC_API = ("PrimitiveExecutionTrace",)
FIELDS = (
    "primitive_id",
    "input_identity",
    "output_identity",
    "contract_identity",
    "dispatch_identity",
    "implementation_identity",
    "result_identity",
    "audit_identity",
    "validation_stage_sequence",
    "trace_identity",
)
STAGES = (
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
IDENTITY = "sha256:" + "1" * 64


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.8 primitive execution trace boundary is missing: {error}")


def _trace(**changes: object):
    module = _module()
    values = {
        "primitive_id": PrimitiveId.INTEGER_ADD,
        "input_identity": IDENTITY,
        "output_identity": IDENTITY,
        "contract_identity": IDENTITY,
        "dispatch_identity": IDENTITY,
        "implementation_identity": IDENTITY,
        "result_identity": IDENTITY,
        "audit_identity": IDENTITY,
        "validation_stage_sequence": STAGES,
    }
    trace_identity = get_execution_trace_identity(**values)
    values.update(changes)
    values["trace_identity"] = changes.get("trace_identity", trace_identity)
    return module.PrimitiveExecutionTrace(**values)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_trace_is_frozen_with_exact_fields() -> None:
    trace = _trace()

    assert tuple(field.name for field in fields(trace)) == FIELDS
    with pytest.raises(FrozenInstanceError):
        trace.trace_identity = "sha256:" + "2" * 64


@pytest.mark.parametrize(
    "changes,error_type",
    (
        ({"primitive_id": "INTEGER_ADD"}, TypeError),
        ({"input_identity": "sha256:bad"}, ValueError),
        ({"output_identity": ""}, ValueError),
        ({"contract_identity": "sha256:" + "A" * 64}, ValueError),
        ({"implementation_identity": 1}, ValueError),
        ({"validation_stage_sequence": list(STAGES)}, TypeError),
        ({"validation_stage_sequence": (*STAGES[:-1], 1)}, TypeError),
        ({"validation_stage_sequence": tuple(reversed(STAGES))}, ValueError),
        ({"trace_identity": IDENTITY}, ValueError),
    ),
)
def test_trace_rejects_invalid_boundary_values(
    changes: dict[str, object],
    error_type: type[Exception],
) -> None:
    with pytest.raises(error_type):
        _trace(**changes)


def test_trace_contains_identities_only() -> None:
    trace = _trace()

    assert type(trace.validation_stage_sequence) is tuple
    assert all(
        type(getattr(trace, name)) is str
        for name in FIELDS[1:8]
    )
    assert not hasattr(trace, "inputs")
    assert not hasattr(trace, "output")
    assert not hasattr(trace, "contract")
    assert not hasattr(trace, "binding")
    assert not hasattr(trace, "dispatch")
    assert not hasattr(trace, "implementation")
    assert not hasattr(trace, "result")
    assert not hasattr(trace, "audit")


def test_identity_helpers_are_deterministic_and_fact_sensitive() -> None:
    module = _module()
    values = importlib.import_module(
        "src.research.temporal_stability.execution_values"
    )
    dispatch_module = importlib.import_module(
        "src.research.temporal_stability.primitive_runtime_dispatch"
    )

    inputs = (values.IntegerValue(2), values.IntegerValue(3))
    same_inputs = (values.IntegerValue(2), values.IntegerValue(3))
    reversed_inputs = tuple(reversed(inputs))
    output = values.IntegerValue(5)
    implementation = dispatch_module.RuntimeImplementation(
        primitive_id=PrimitiveId.INTEGER_ADD,
        implementation_id="A7_INTEGER_ADD_V1",
        implementation_version=1,
        handler=lambda values: values.IntegerValue(5),
    )
    version_two = dispatch_module.RuntimeImplementation(
        primitive_id=PrimitiveId.INTEGER_ADD,
        implementation_id="A7_INTEGER_ADD_V1",
        implementation_version=2,
        handler=lambda values: values.IntegerValue(5),
    )

    assert get_execution_input_identity(PrimitiveId.INTEGER_ADD, inputs) == (
        get_execution_input_identity(PrimitiveId.INTEGER_ADD, same_inputs)
    )
    assert get_execution_input_identity(PrimitiveId.INTEGER_ADD, inputs) != (
        get_execution_input_identity(PrimitiveId.INTEGER_ADD, reversed_inputs)
    )
    assert get_execution_output_identity(PrimitiveId.INTEGER_ADD, output) != (
        get_execution_output_identity(
            PrimitiveId.INTEGER_ADD,
            values.IntegerValue(6),
        )
    )
    assert get_runtime_implementation_identity(implementation) != (
        get_runtime_implementation_identity(version_two)
    )


def test_trace_identity_is_deterministic_and_provenance_sensitive() -> None:
    module = _module()
    facts = {
        "primitive_id": PrimitiveId.INTEGER_ADD,
        "input_identity": "sha256:" + "1" * 64,
        "output_identity": "sha256:" + "2" * 64,
        "contract_identity": "sha256:" + "3" * 64,
        "dispatch_identity": "sha256:" + "4" * 64,
        "implementation_identity": "sha256:" + "5" * 64,
        "result_identity": "sha256:" + "6" * 64,
        "audit_identity": "sha256:" + "7" * 64,
        "validation_stage_sequence": STAGES,
    }

    identity = get_execution_trace_identity(**facts)
    assert identity == get_execution_trace_identity(**dict(facts))
    changed = dict(facts)
    changed["output_identity"] = "sha256:" + "8" * 64
    assert identity != get_execution_trace_identity(**changed)
