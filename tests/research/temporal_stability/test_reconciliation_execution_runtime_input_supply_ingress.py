"""Contract for reconciliation execution input-supply ingress."""

from __future__ import annotations

import inspect
import typing

from src.research.temporal_stability.reconciliation_execution_runtime import (
    execute_reconciliation_plan,
)
from src.research.temporal_stability.reconciliation_runtime_input_supply import (
    VerifiedRuntimeInputSupply,
)


def test_runtime_input_supplies_accept_only_verified_supply_carriers() -> None:
    hints = typing.get_type_hints(execute_reconciliation_plan)
    annotation = hints["input_supplies"]

    assert typing.get_origin(annotation) is tuple
    assert typing.get_args(annotation) == (
        VerifiedRuntimeInputSupply,
        Ellipsis,
    )


def test_runtime_projects_verified_supplies_without_owning_supply_creation() -> None:
    source = inspect.getsource(execute_reconciliation_plan)

    assert "project_reconciliation_node_inputs" in source
    assert "VerifiedRuntimeInputSupply(" not in source
    assert "supply_validated_runtime_observation_pair(" not in source
