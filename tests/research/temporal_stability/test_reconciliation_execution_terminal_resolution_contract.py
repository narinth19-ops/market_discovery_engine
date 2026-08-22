"""RED contract for reconciliation terminal-output resolution."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, replace
import importlib
import inspect

import pytest

from tests.research.temporal_stability.test_reconciliation_runtime_input_supply import (
    _plan,
)

RUNTIME_MODULE = (
    "src.research.temporal_stability.reconciliation_execution_runtime"
)


def _runtime():
    return importlib.import_module(RUNTIME_MODULE)


def _sha(char: str) -> str:
    return "sha256:" + char * 64


def _terminal():
    return _plan().terminal_bindings[0]


def _producer():
    terminal = _terminal()
    return next(
        node
        for node in _plan().nodes
        if (
            node.reconciliation_id == terminal.reconciliation_id
            and node.node_id == terminal.producer_node_id
            and node.output_binding == terminal.terminal_output_binding
        )
    )


def _output(
    *,
    reconciliation_id: str | None = None,
    producer_node_id: str | None = None,
    output_binding: str | None = None,
    output=17,
    output_identity: str | None = None,
):
    terminal = _terminal()
    return _runtime()._ReconciliationRuntimeOutput(
        reconciliation_id=(
            terminal.reconciliation_id
            if reconciliation_id is None
            else reconciliation_id
        ),
        producer_node_id=(
            terminal.producer_node_id
            if producer_node_id is None
            else producer_node_id
        ),
        output_binding=(
            terminal.terminal_output_binding
            if output_binding is None
            else output_binding
        ),
        output=output,
        output_identity=(
            _sha("a")
            if output_identity is None
            else output_identity
        ),
    )


def _resolve(outputs=None):
    return _runtime()._resolve_reconciliation_terminal_output(
        _terminal(),
        (_output(),) if outputs is None else outputs,
    )


def test_runtime_owns_private_terminal_result_carrier() -> None:
    module = _runtime()

    assert hasattr(module, "_ReconciliationTerminalResult")

    result = module._ReconciliationTerminalResult(
        reconciliation_id="RECON_001",
        producer_node_id="node",
        terminal_output_binding="value",
        observed_type="Integer",
        output=17,
        output_identity=_sha("a"),
    )

    assert tuple(field.name for field in fields(result)) == (
        "reconciliation_id",
        "producer_node_id",
        "terminal_output_binding",
        "observed_type",
        "output",
        "output_identity",
    )

    assert "_ReconciliationTerminalResult" not in module.__all__

    with pytest.raises(FrozenInstanceError):
        result.observed_type = "changed"

    with pytest.raises(ValueError, match="output_identity"):
        replace(result, output_identity="sha256:" + "g" * 64)


def test_terminal_resolution_has_single_private_runtime_owner() -> None:
    source = inspect.getsource(_runtime())

    assert "def _resolve_reconciliation_terminal_output(" in source
    assert "_ReconciliationTerminalResult(" in source


def test_terminal_resolves_by_exact_attested_coordinates() -> None:
    terminal = _terminal()
    result = _resolve()

    assert result.reconciliation_id == terminal.reconciliation_id
    assert result.producer_node_id == terminal.producer_node_id
    assert (
        result.terminal_output_binding
        == terminal.terminal_output_binding
    )


@pytest.mark.parametrize(
    "changed",
    (
        {"reconciliation_id": "RECON_CHANGED"},
        {"producer_node_id": "changed"},
        {"output_binding": "changed"},
    ),
)
def test_terminal_rejects_wrong_routing_coordinates(changed) -> None:
    with pytest.raises(ValueError):
        _resolve(outputs=(_output(**changed),))


def test_terminal_rejects_missing_and_duplicate_runtime_output() -> None:
    with pytest.raises(ValueError):
        _resolve(outputs=())

    output = _output()

    with pytest.raises(ValueError):
        _resolve(outputs=(output, output))


def test_terminal_preserves_exact_semantic_output() -> None:
    value = object()

    result = _resolve(
        outputs=(
            _output(
                output=value,
                output_identity=_sha("b"),
            ),
        )
    )

    assert result.output is value


def test_terminal_preserves_canonical_output_identity() -> None:
    identity = _sha("c")

    result = _resolve(
        outputs=(
            _output(
                output=object(),
                output_identity=identity,
            ),
        )
    )

    assert result.output_identity == identity


def test_terminal_output_identity_does_not_depend_on_output_repr() -> None:
    class Output:
        def __init__(self, label: str) -> None:
            self.label = label

        def __repr__(self) -> str:
            return self.label

    first = _resolve(
        outputs=(
            _output(
                output=Output("first"),
                output_identity=_sha("d"),
            ),
        )
    )

    second = _resolve(
        outputs=(
            _output(
                output=Output("second"),
                output_identity=_sha("d"),
            ),
        )
    )

    assert first.output_identity == second.output_identity


def test_terminal_observed_type_matches_producer_output_type_exactly() -> None:
    terminal = _terminal()
    producer = _producer()

    assert producer.output_type == terminal.observed_type

    forged = replace(
        terminal,
        observed_type="ChangedType",
    )

    with pytest.raises(ValueError):
        _runtime()._resolve_reconciliation_terminal_output(
            forged,
            (_output(),),
            producer_output_type=producer.output_type,
        )


def test_runtime_resolves_all_attested_terminals_after_execution() -> None:
    source = inspect.getsource(
        _runtime().execute_reconciliation_plan
    )

    assert "plan.terminal_bindings" in source
    assert "_resolve_reconciliation_terminal_output(" in source


def test_terminal_semantic_results_do_not_enter_persisted_runtime_receipt() -> None:
    module = _runtime()

    assert tuple(
        field.name
        for field in fields(
            module.ReconciliationExecutionRuntimeReceipt
        )
    ) == (
        "plan_identity",
        "readiness_identity",
        "executed_node_count",
        "node_execution_packages",
        "output_bindings",
        "execution_identity",
    )

    source = inspect.getsource(
        module.ReconciliationExecutionRuntimeReceipt
    )

    assert "terminal_results" not in source
    assert "terminal_output" not in source


def test_terminal_resolution_does_not_duplicate_a7_execution() -> None:
    source = inspect.getsource(
        _runtime()._resolve_reconciliation_terminal_output
    )

    forbidden = (
        "execute_primitive(",
        "_execute_reconciliation_invocation(",
        "get_execution_output_identity(",
        "repr(",
    )

    assert all(token not in source for token in forbidden)
