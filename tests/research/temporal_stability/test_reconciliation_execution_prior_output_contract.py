"""RED contract for reconciliation prior-output runtime routing."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, replace
import importlib
import inspect

import pytest

from src.research.temporal_stability.attested_reconciliation_execution_plan import (
    PriorOutputBinding,
)
from src.research.temporal_stability.reconciliation_execution_invocation import (
    ReconciliationExecutionReceipt,
)
from tests.research.temporal_stability.test_reconciliation_runtime_input_supply import (
    _plan,
)


RUNTIME_MODULE = (
    "src.research.temporal_stability.reconciliation_execution_runtime"
)
PROJECTION_MODULE = (
    "src.research.temporal_stability.reconciliation_execution_input_projection"
)
INVOCATION_MODULE = (
    "src.research.temporal_stability.reconciliation_execution_invocation"
)


def _runtime():
    return importlib.import_module(RUNTIME_MODULE)


def _projection():
    return importlib.import_module(PROJECTION_MODULE)


def _invocation():
    return importlib.import_module(INVOCATION_MODULE)


def _carrier(
    *,
    reconciliation_id: str = "RECON_010",
    producer_node_id: str = "producer",
    output_binding: str = "prior_value",
    output=17,
    output_identity: str = "sha256:" + "a" * 64,
):
    return _runtime()._ReconciliationRuntimeOutput(
        reconciliation_id=reconciliation_id,
        producer_node_id=producer_node_id,
        output_binding=output_binding,
        output=output,
        output_identity=output_identity,
    )


def _node(
    *,
    reconciliation_id: str = "RECON_010",
    producer_node_id: str = "producer",
    output_binding: str = "prior_value",
):
    template = next(
        node
        for node in _plan().nodes
        if node.reconciliation_id == "RECON_010"
    )
    return replace(
        template,
        reconciliation_id=reconciliation_id,
        ordered_inputs=(
            PriorOutputBinding(1, producer_node_id, output_binding),
        ),
    )


def _invoke(node=None, outputs=None):
    return _projection().project_reconciliation_node_inputs(
        node or _node(),
        (),
        (_carrier(),) if outputs is None else outputs,
    )


def test_runtime_owns_exact_frozen_internal_output_carrier() -> None:
    module = _runtime()
    output = _carrier()
    assert tuple(field.name for field in fields(output)) == (
        "reconciliation_id",
        "producer_node_id",
        "output_binding",
        "output",
        "output_identity",
    )
    assert "_ReconciliationRuntimeOutput" not in module.__all__
    with pytest.raises(FrozenInstanceError):
        output.output_binding = "changed"
    with pytest.raises(ValueError, match="output_identity"):
        _carrier(output_identity="sha256:" + "g" * 64)


def test_invocation_owner_captures_a7_semantic_output_and_trace_identity() -> None:
    source = inspect.getsource(_invocation())

    assert "evidence.result.output" in source
    assert "evidence.trace.output_identity" in source


def test_runtime_consumes_private_invocation_execution_output() -> None:
    source = inspect.getsource(
        _runtime().execute_reconciliation_plan
    )

    assert "invocation_execution.output" in source
    assert "invocation_execution.output_identity" in source

    forbidden = (
        "evidence.result.output",
        "evidence.trace.output_identity",
        "execute_primitive(",
    )

    assert all(
        token not in source
        for token in forbidden
    )


@pytest.mark.parametrize(
    "changed",
    (
        {"reconciliation_id": "RECON_011"},
        {"producer_node_id": "other"},
        {"output_binding": "other"},
    ),
)
def test_prior_output_resolution_rejects_wrong_coordinates(changed) -> None:
    with pytest.raises(ValueError):
        _invoke(outputs=(_carrier(**changed),))


def test_prior_output_resolution_rejects_missing_and_duplicate() -> None:
    with pytest.raises(ValueError):
        _invoke(outputs=())
    output = _carrier()
    with pytest.raises(ValueError):
        _invoke(outputs=(output, output))


def test_prior_output_separates_execution_value_from_identity_projection() -> None:
    output = object()
    identity = "sha256:" + "d" * 64
    invocation = _invoke(outputs=(_carrier(output=output, output_identity=identity),))
    assert invocation.inputs == (output,)
    assert invocation.inputs[0] is output
    projection = str(invocation.input_identity_projection)
    assert "PRIOR_OUTPUT" in projection
    assert "producer" in projection
    assert "prior_value" in projection
    assert identity in projection


@pytest.mark.parametrize(
    ("node_changes", "output_changes"),
    (
        ({}, {"output_identity": "sha256:" + "b" * 64}),
        ({"producer_node_id": "other"}, {"producer_node_id": "other"}),
        ({"output_binding": "other"}, {"output_binding": "other"}),
    ),
)
def test_prior_output_identity_is_sensitive_to_routing_facts(
    node_changes,
    output_changes,
) -> None:
    original = _invoke()
    changed = _invoke(
        node=_node(**node_changes),
        outputs=(_carrier(**output_changes),),
    )
    assert original.invocation_identity != changed.invocation_identity


def test_prior_output_identity_does_not_depend_on_output_repr() -> None:
    class Output:
        def __init__(self, label: str) -> None:
            self.label = label

        def __repr__(self) -> str:
            return self.label

    first = _invoke(outputs=(_carrier(output=Output("first")),))
    second = _invoke(outputs=(_carrier(output=Output("second")),))
    assert first.invocation_identity == second.invocation_identity


def test_existing_execution_ownership_remains_unchanged() -> None:
    assert tuple(field.name for field in fields(ReconciliationExecutionReceipt)) == (
        "invocation_identity",
        "evidence_identity",
        "receipt_identity",
    )
    invocation_source = inspect.getsource(importlib.import_module(INVOCATION_MODULE))
    runtime_source = inspect.getsource(_runtime())
    projection_source = inspect.getsource(_projection())
    assert "execute_primitive(" in invocation_source
    assert "_ReconciliationRuntimeOutput(" in runtime_source
    assert "PriorOutputBinding" in projection_source
    assert "hashlib.sha256" not in inspect.getsource(
        _projection().project_reconciliation_node_inputs
    )


def test_end_to_end_prior_output_reaches_consumer_without_changing_receipt() -> None:
    output = object()
    identity = "sha256:" + "e" * 64
    invocation = _invoke(outputs=(_carrier(output=output, output_identity=identity),))
    assert invocation.inputs[0] is output
    assert identity in str(invocation.input_identity_projection)
    assert tuple(field.name for field in fields(ReconciliationExecutionReceipt)) == (
        "invocation_identity",
        "evidence_identity",
        "receipt_identity",
    )
