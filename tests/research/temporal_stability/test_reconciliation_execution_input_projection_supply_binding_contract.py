"""RED contract for verified supply binding at reconciliation input projection."""

from __future__ import annotations

from dataclasses import replace
import importlib

import pytest

from src.research.temporal_stability.attested_reconciliation_execution_plan import (
    SourceInputBinding,
)
from src.research.temporal_stability.reconciliation_runtime_input_supply import (
    VerifiedRuntimeInputSupply,
)

PROJECTION_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_input_projection"
)

SUPPLY_TEST_MODULE = (
    "tests.research.temporal_stability."
    "test_reconciliation_runtime_input_supply"
)


def _projection_module():
    return importlib.import_module(PROJECTION_MODULE)


def _supply_test_module():
    return importlib.import_module(SUPPLY_TEST_MODULE)


def _canonical_pair_supply():
    """
    Reuse the committed supply owner fixture instead of reconstructing
    VerifiedRuntimeInputSupply authority inside this contract.
    """
    module = _supply_test_module()
    return module._valid_runtime_pair_supply()


def _node_for_supply(supply: VerifiedRuntimeInputSupply):
    """
    Resolve the exact canonical plan node already bound to this supply.
    """
    module = _supply_test_module()
    plan = module._plan()

    matches = tuple(
        node
        for node in plan.nodes
        if node.reconciliation_id == supply.reconciliation_id
        and node.node_id == supply.consumer_node_id
    )

    assert len(matches) == 1
    node = matches[0]

    binding = node.ordered_inputs[supply.input_ordinal - 1]
    assert type(binding) is SourceInputBinding
    assert binding.source_binding_identity == supply.source_binding_identity

    return node


def test_canonical_verified_supply_projects_successfully() -> None:
    projection = _projection_module()
    supply = _canonical_pair_supply()
    node = _node_for_supply(supply)

    invocation = projection.project_reconciliation_node_inputs(
        node,
        (supply,),
        (),
    )

    assert invocation.inputs[supply.input_ordinal - 1] is supply.value


def test_projection_rejects_wrong_source_binding_identity() -> None:
    projection = _projection_module()
    supply = _canonical_pair_supply()
    node = _node_for_supply(supply)

    forged = object.__new__(VerifiedRuntimeInputSupply)
    for name, value in vars(supply).items():
        object.__setattr__(forged, name, value)

    object.__setattr__(
        forged,
        "source_binding_identity",
        "sha256:" + "f" * 64,
    )

    assert forged.consumer_node_id == supply.consumer_node_id
    assert forged.input_ordinal == supply.input_ordinal
    assert forged.value is supply.value
    assert forged.source_binding_identity != (
        node.ordered_inputs[supply.input_ordinal - 1]
        .source_binding_identity
    )

    with pytest.raises(
        ValueError,
        match="source supply binding mismatch",
    ):
        projection.project_reconciliation_node_inputs(
            node,
            (forged,),
            (),
        )


def test_projection_rejects_wrong_reconciliation_identity() -> None:
    projection = _projection_module()
    supply = _canonical_pair_supply()
    node = _node_for_supply(supply)

    forged = object.__new__(VerifiedRuntimeInputSupply)
    for name, value in vars(supply).items():
        object.__setattr__(forged, name, value)

    object.__setattr__(
        forged,
        "reconciliation_id",
        "RECON_WRONG",
    )

    assert forged.consumer_node_id == supply.consumer_node_id
    assert forged.input_ordinal == supply.input_ordinal
    assert forged.source_binding_identity == supply.source_binding_identity
    assert forged.value is supply.value
    assert forged.reconciliation_id != node.reconciliation_id

    with pytest.raises(
        ValueError,
        match="source supply reconciliation mismatch",
    ):
        projection.project_reconciliation_node_inputs(
            node,
            (forged,),
            (),
        )


def test_projection_does_not_match_only_node_and_ordinal() -> None:
    source = importlib.import_module(PROJECTION_MODULE)
    text = __import__("inspect").getsource(
        source.project_reconciliation_node_inputs
    )

    assert "source_binding_identity" in text
    assert "reconciliation_id" in text


def test_binding_validation_happens_before_value_projection() -> None:
    projection = _projection_module()
    supply = _canonical_pair_supply()
    node = _node_for_supply(supply)

    forged = object.__new__(VerifiedRuntimeInputSupply)
    for name, value in vars(supply).items():
        object.__setattr__(forged, name, value)

    object.__setattr__(
        forged,
        "source_binding_identity",
        "sha256:" + "e" * 64,
    )
    object.__setattr__(
        forged,
        "value",
        object(),
    )

    with pytest.raises(
        ValueError,
        match="source supply binding mismatch",
    ):
        projection.project_reconciliation_node_inputs(
            node,
            (forged,),
            (),
        )


def test_projection_preserves_supply_value_object_after_binding_validation() -> None:
    projection = _projection_module()
    supply = _canonical_pair_supply()
    node = _node_for_supply(supply)

    invocation = projection.project_reconciliation_node_inputs(
        node,
        (supply,),
        (),
    )

    assert invocation.inputs[supply.input_ordinal - 1] is supply.value


def test_invocation_identity_does_not_gain_supply_identity_contract() -> None:
    projection = _projection_module()
    supply = _canonical_pair_supply()
    node = _node_for_supply(supply)

    invocation = projection.project_reconciliation_node_inputs(
        node,
        (supply,),
        (),
    )

    expected = projection._identity(
        {
            "primitive_id": node.primitive_id.value,
            "node_id": node.node_id,
            "input_identity_projection": [
                projection._project_identity_value(value)
                for value in invocation.input_identity_projection
            ],
        }
    )

    assert invocation.invocation_identity == expected
