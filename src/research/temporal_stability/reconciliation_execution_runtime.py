"""Execution orchestration boundary for attested reconciliation plans."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re
from typing import TYPE_CHECKING

from .attested_reconciliation_execution_plan import (
    AttestedReconciliationExecutionPlan,
    ReconciliationTerminalBinding,
)
from .reconciliation_execution_invocation import (
    _execute_reconciliation_invocation,
)

if TYPE_CHECKING:
    from .reconciliation_execution_invocation import (
        ReconciliationExecutionReceipt,
    )
from .reconciliation_execution_input_projection import (
    project_reconciliation_node_inputs,
)
from .reconciliation_runtime_input_supply import (
    VerifiedRuntimeInputSupply,
)
from .primitive_execution_runtime import PrimitiveExecutionRuntime
from .primitive_registry_binding import PrimitiveRegistryBinding
from .primitive_runtime_dispatch import RuntimeDispatchRegistry


__all__ = (
    "ReconciliationExecutionRuntimeReceipt",
    "execute_reconciliation_plan",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _identity(value: object) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class ReconciliationExecutionRuntimeReceipt:
    plan_identity: str
    readiness_identity: str
    executed_node_count: int
    node_execution_packages: tuple[
        "ReconciliationExecutionReceipt",
        ...
    ]
    output_bindings: tuple[
        tuple[str, object],
        ...
    ]
    execution_identity: str

    def __post_init__(self) -> None:
        for name in (
            "plan_identity",
            "readiness_identity",
            "execution_identity",
        ):
            value = getattr(self, name)
            if (
                type(value) is not str
                or _IDENTITY.fullmatch(value) is None
            ):
                raise ValueError(
                    f"{name} must be SHA256 identity"
                )

        if type(self.executed_node_count) is not int:
            raise TypeError(
                "executed_node_count must be exact int"
            )

        if self.executed_node_count != len(
            self.node_execution_packages
        ):
            raise ValueError(
                "executed node count mismatch"
            )

        expected = _identity(
            {
                "plan_identity": self.plan_identity,
                "readiness_identity": self.readiness_identity,
                "executed_node_count": self.executed_node_count,
                "node_execution_packages": [
                    package.receipt_identity
                    for package in self.node_execution_packages
                ],
                "output_bindings": [
                    {
                        "binding": binding,
                        "identity": value,
                    }
                    for binding, value in self.output_bindings
                ],
            }
        )

        if self.execution_identity != expected:
            raise ValueError(
                "execution identity mismatch"
            )


@dataclass(frozen=True)
class _ReconciliationRuntimeOutput:
    reconciliation_id: str
    producer_node_id: str
    output_binding: str
    output: object
    output_identity: str

    def __post_init__(self) -> None:
        for name in (
            "reconciliation_id",
            "producer_node_id",
            "output_binding",
        ):
            value = getattr(self, name)
            if type(value) is not str or not value:
                raise TypeError(f"{name} must be nonempty exact str")

        if (
            type(self.output_identity) is not str
            or _IDENTITY.fullmatch(self.output_identity) is None
        ):
            raise ValueError("output_identity must be SHA256 identity")


@dataclass(frozen=True)
class _ReconciliationTerminalResult:
    reconciliation_id: str
    producer_node_id: str
    terminal_output_binding: str
    observed_type: str
    output: object
    output_identity: str

    def __post_init__(self) -> None:
        for name in (
            "reconciliation_id",
            "producer_node_id",
            "terminal_output_binding",
            "observed_type",
        ):
            value = getattr(self, name)
            if type(value) is not str or not value:
                raise TypeError(
                    f"{name} must be nonempty exact str"
                )

        if (
            type(self.output_identity) is not str
            or _IDENTITY.fullmatch(self.output_identity) is None
        ):
            raise ValueError(
                "output_identity must be SHA256 identity"
            )


def _resolve_reconciliation_terminal_output(
    terminal: ReconciliationTerminalBinding,
    outputs: tuple[_ReconciliationRuntimeOutput, ...],
    *,
    producer_output_type: str | None = None,
) -> _ReconciliationTerminalResult:
    if type(terminal) is not ReconciliationTerminalBinding:
        raise TypeError(
            "terminal must be exact ReconciliationTerminalBinding"
        )

    if (
        producer_output_type is not None
        and (
            type(producer_output_type) is not str
            or not producer_output_type
        )
    ):
        raise TypeError(
            "producer_output_type must be nonempty exact str"
        )

    if type(outputs) is not tuple:
        raise TypeError(
            "outputs must be exact tuple"
        )

    if any(
        type(value) is not _ReconciliationRuntimeOutput
        for value in outputs
    ):
        raise TypeError(
            "outputs contains wrong carrier"
        )

    matches = tuple(
        value
        for value in outputs
        if (
            value.reconciliation_id
            == terminal.reconciliation_id
            and value.producer_node_id
            == terminal.producer_node_id
            and value.output_binding
            == terminal.terminal_output_binding
        )
    )

    if len(matches) != 1:
        raise ValueError(
            "terminal output does not resolve exactly once"
        )

    if (
        producer_output_type is not None
        and producer_output_type != terminal.observed_type
    ):
        raise ValueError(
            "terminal observed type does not match producer output type"
        )

    selected = matches[0]

    return _ReconciliationTerminalResult(
        reconciliation_id=terminal.reconciliation_id,
        producer_node_id=terminal.producer_node_id,
        terminal_output_binding=(
            terminal.terminal_output_binding
        ),
        observed_type=terminal.observed_type,
        output=selected.output,
        output_identity=selected.output_identity,
    )


def execute_reconciliation_plan(
    plan: AttestedReconciliationExecutionPlan,
    readiness: object,
    input_supplies: tuple[VerifiedRuntimeInputSupply, ...],
    binding: PrimitiveRegistryBinding,
    dispatch: RuntimeDispatchRegistry,
) -> ReconciliationExecutionRuntimeReceipt:

    if type(plan) is not AttestedReconciliationExecutionPlan:
        raise TypeError(
            "plan must be exact AttestedReconciliationExecutionPlan"
        )

    if not getattr(readiness, "ready"):
        raise ValueError(
            "reconciliation execution is not ready"
        )

    if type(input_supplies) is not tuple:
        raise TypeError(
            "input_supplies must be exact tuple"
        )

    packages = []
    outputs: list[_ReconciliationRuntimeOutput] = []
    output_bindings = []

    runtime = PrimitiveExecutionRuntime(
        binding=binding,
        dispatch=dispatch,
    )

    for node in plan.nodes:
        invocation = project_reconciliation_node_inputs(
            node,
            input_supplies,
            tuple(outputs),
        )

        invocation_execution = _execute_reconciliation_invocation(
            invocation,
            runtime,
        )

        packages.append(invocation_execution.receipt)

        outputs.append(
            _ReconciliationRuntimeOutput(
                reconciliation_id=node.reconciliation_id,
                producer_node_id=node.node_id,
                output_binding=node.output_binding,
                output=invocation_execution.output,
                output_identity=invocation_execution.output_identity,
            )
        )
        output_bindings.append(
            (
                node.output_binding,
                invocation_execution.receipt.evidence_identity,
            )
        )

    nodes_by_coordinates = {
        (
            node.reconciliation_id,
            node.node_id,
            node.output_binding,
        ): node
        for node in plan.nodes
    }

    terminal_results = tuple(
        _resolve_reconciliation_terminal_output(
            terminal,
            nodes_by_coordinates[
                (
                    terminal.reconciliation_id,
                    terminal.producer_node_id,
                    terminal.terminal_output_binding,
                )
            ].output_type,
            tuple(outputs),
        )
        for terminal in plan.terminal_bindings
    )

    if len(terminal_results) != len(plan.terminal_bindings):
        raise ValueError(
            "terminal result inventory mismatch"
        )

    facts = {
        "plan_identity": plan.plan_identity,
        "readiness_identity": readiness.readiness_identity,
        "executed_node_count": len(packages),
        "node_execution_packages": tuple(packages),
        "output_bindings": tuple(output_bindings),
    }

    return ReconciliationExecutionRuntimeReceipt(
        **facts,
        execution_identity=_identity(facts),
    )
