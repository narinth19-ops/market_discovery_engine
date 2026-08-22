"""RED contract for A9 reconciliation execution input projection."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
import importlib
import inspect

import pytest


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_input_projection"
)

PUBLIC_API = (
    "ReconciliationPrimitiveInvocation",
    "project_reconciliation_node_inputs",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"A9 input projection boundary missing: {error}"
        )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_invocation_carrier_is_frozen() -> None:
    module = _module()

    from src.research.temporal_stability.primitive_contract_domain import (
        PrimitiveId,
    )

    invocation_identity = module._identity(
        {
            "primitive_id": next(iter(PrimitiveId)).value,
            "node_id": "node",
            "input_identity_projection": [],
        }
    )

    invocation = module.ReconciliationPrimitiveInvocation(
        primitive_id=next(iter(PrimitiveId)),
        node_id="node",
        inputs=(),
        input_identity_projection=(),
        invocation_identity=invocation_identity,
    )

    assert tuple(
        field.name for field in fields(invocation)
    ) == (
        "primitive_id",
        "node_id",
        "inputs",
        "input_identity_projection",
        "invocation_identity",
    )

    with pytest.raises(FrozenInstanceError):
        invocation.node_id = "changed"


def test_projection_function_has_exact_boundary() -> None:
    signature = inspect.signature(
        _module().project_reconciliation_node_inputs
    )

    assert tuple(signature.parameters) == (
        "node",
        "supplies",
        "prior_outputs",
    )


def test_projection_does_not_execute_primitive() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "execute_primitive(",
        ".handler(",
        "PrimitiveExecutionResult(",
        "PrimitiveExecutionTrace(",
        "PrimitiveExecutionEvidencePackage(",
    )

    assert all(
        token not in source
        for token in forbidden
    )


def test_projection_module_exists() -> None:
    _module()
