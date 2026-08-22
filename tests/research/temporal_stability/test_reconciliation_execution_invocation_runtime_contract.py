"""RED contract for reconciliation invocation runtime carrier ownership."""

from __future__ import annotations

import importlib
import inspect

import pytest

from src.research.temporal_stability.primitive_execution_runtime import (
    PrimitiveExecutionRuntime,
)
from src.research.temporal_stability.reconciliation_execution_input_projection import (
    ReconciliationPrimitiveInvocation,
)


INVOCATION_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_invocation"
)

RUNTIME_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_runtime"
)


def _invocation_module():
    return importlib.import_module(INVOCATION_MODULE)


def _runtime_module():
    return importlib.import_module(RUNTIME_MODULE)


def test_invocation_runtime_parameter_is_explicit_primitive_execution_runtime() -> None:
    signature = inspect.signature(
        _invocation_module().execute_reconciliation_invocation
    )

    parameter = signature.parameters["runtime"]

    assert parameter.annotation in (
        PrimitiveExecutionRuntime,
        "PrimitiveExecutionRuntime",
    )


def test_invocation_rejects_non_primitive_execution_runtime() -> None:
    module = _invocation_module()

    invocation = object.__new__(ReconciliationPrimitiveInvocation)

    with pytest.raises(
        TypeError,
        match="runtime must be an exact PrimitiveExecutionRuntime",
    ):
        module.execute_reconciliation_invocation(
            invocation,
            object(),
        )


def test_execution_runtime_uses_explicit_primitive_execution_runtime_carrier() -> None:
    source = inspect.getsource(_runtime_module())

    assert "PrimitiveExecutionRuntime(" in source
    assert '"ReconciliationInvocationRuntime"' not in source
    assert "'ReconciliationInvocationRuntime'" not in source


def test_execution_runtime_does_not_create_dynamic_runtime_type() -> None:
    source = inspect.getsource(_runtime_module())

    assert "runtime = type(" not in source
