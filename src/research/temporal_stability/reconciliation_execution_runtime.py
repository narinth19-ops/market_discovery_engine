"""Execution orchestration boundary for attested reconciliation plans."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re
from typing import TYPE_CHECKING

from .attested_reconciliation_execution_plan import (
    AttestedReconciliationExecutionPlan,
)
from .reconciliation_execution_invocation import (
    execute_reconciliation_invocation,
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
    outputs = []

    runtime = type(
        "ReconciliationInvocationRuntime",
        (),
        {
            "binding": binding,
            "dispatch": dispatch,
        },
    )()

    for node in plan.nodes:
        invocation = project_reconciliation_node_inputs(
            node,
            input_supplies,
            tuple(outputs),
        )

        receipt = execute_reconciliation_invocation(
            invocation,
            runtime,
        )

        packages.append(receipt)

        outputs.append(
            (
                node.output_binding,
                receipt.evidence_identity,
            )
        )

    facts = {
        "plan_identity": plan.plan_identity,
        "readiness_identity": readiness.readiness_identity,
        "executed_node_count": len(packages),
        "node_execution_packages": tuple(packages),
        "output_bindings": tuple(outputs),
    }

    return ReconciliationExecutionRuntimeReceipt(
        **facts,
        execution_identity=_identity(facts),
    )
