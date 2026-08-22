"""RED contract for source identity preservation into reconciliation invocation."""

from __future__ import annotations

import importlib
import inspect
from dataclasses import FrozenInstanceError, fields, replace

import pytest

from src.research.temporal_stability.attested_reconciliation_execution_plan import (
    AuthorityValueInputBinding,
    CanonicalBooleanValue,
    CanonicalIntegerValue,
    CanonicalMappingValue,
    CanonicalUtf8StringValue,
    TypedLiteralInputBinding,
)

PROJECTION_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_input_projection"
)

SUPPLY_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_runtime_input_supply"
)
SUPPLY_TEST_MODULE = (
    "tests.research.temporal_stability."
    "test_reconciliation_runtime_input_supply"
)


def _projection():
    return importlib.import_module(PROJECTION_MODULE)


def _supply():
    return importlib.import_module(SUPPLY_MODULE)


def _supply_test():
    return importlib.import_module(SUPPLY_TEST_MODULE)


def test_source_projection_must_consume_verified_value_identity() -> None:
    source = inspect.getsource(
        _projection().project_reconciliation_node_inputs
    )

    assert "value_identity" in source


def test_source_projection_must_not_use_repr_as_source_identity_contract() -> None:
    source = inspect.getsource(_projection())

    assert "return repr(value)" not in source


def test_invocation_identity_contract_must_not_depend_on_generic_object_repr() -> None:
    assert "repr(" not in inspect.getsource(_projection())


def test_verified_supply_value_identity_is_already_canonical_identity_owner() -> None:
    source = inspect.getsource(_supply().VerifiedRuntimeInputSupply)

    assert "value_identity" in source
    assert "value_identity does not match physical dataset" in source
    assert "value_identity does not match external attestation" in source
    assert "value_identity does not match runtime observation pair" in source


def test_projection_must_not_recompute_source_carrier_identity() -> None:
    source = inspect.getsource(
        _projection().project_reconciliation_node_inputs
    )

    forbidden = (
        "get_physical_dataset_identity(",
        "_runtime_pair_value_identity(",
        "external_attestation_identity",
        "validate_independent_runtime_observation_pair(",
    )

    assert all(token not in source for token in forbidden)


def test_projection_remains_owner_of_binding_validation() -> None:
    source = inspect.getsource(
        _projection().project_reconciliation_node_inputs
    )

    assert "selected.reconciliation_id" in source
    assert "selected.source_binding_identity" in source


def test_invocation_carrier_does_not_gain_supply_carrier() -> None:
    module = _projection()

    fields = tuple(
        module.ReconciliationPrimitiveInvocation.__dataclass_fields__
    )

    assert fields == (
        "primitive_id",
        "node_id",
        "inputs",
        "input_identity_projection",
        "invocation_identity",
    )


def _source_projection(value_identity: str) -> CanonicalMappingValue:
    return CanonicalMappingValue(
        (
            ("kind", CanonicalUtf8StringValue("SOURCE")),
            ("value_identity", CanonicalUtf8StringValue(value_identity)),
        )
    )


def _canonical_supply_and_node():
    helper = _supply_test()
    supply = helper._valid_runtime_pair_supply()
    plan = helper._plan()
    node = next(
        node
        for node in plan.nodes
        if node.reconciliation_id == supply.reconciliation_id
        and node.node_id == supply.consumer_node_id
    )
    return supply, node


def _invocation(*, inputs=None, projection=None, identity=None):
    module = _projection()
    supply, node = _canonical_supply_and_node()
    resolved = projection or (_source_projection(supply.value_identity),)
    expected = module._identity(
        {
            "primitive_id": node.primitive_id.value,
            "node_id": node.node_id,
            "input_identity_projection": [
                module._project_identity_value(value)
                for value in resolved
            ],
        }
    )
    return module.ReconciliationPrimitiveInvocation(
        primitive_id=node.primitive_id,
        node_id=node.node_id,
        inputs=(supply.value,) if inputs is None else inputs,
        input_identity_projection=resolved,
        invocation_identity=expected if identity is None else identity,
    )


def test_identity_projection_is_exact_frozen_canonical_tuple() -> None:
    invocation = _invocation()
    assert tuple(field.name for field in fields(invocation)) == (
        "primitive_id",
        "node_id",
        "inputs",
        "input_identity_projection",
        "invocation_identity",
    )
    with pytest.raises(FrozenInstanceError):
        invocation.input_identity_projection = ()
    with pytest.raises(TypeError):
        _invocation(projection=(object(),))


def test_identity_recomputation_uses_projection_not_execution_inputs() -> None:
    assert (
        _invocation(inputs=(object(),)).invocation_identity
        == _invocation(inputs=(object(),)).invocation_identity
    )


def test_changed_projection_changes_identity_and_stale_identity_is_rejected() -> None:
    original = _invocation()
    changed = (_source_projection("sha256:" + "f" * 64),)
    assert _invocation(projection=changed).invocation_identity != original.invocation_identity
    with pytest.raises(ValueError, match="invocation_identity mismatch"):
        _invocation(projection=changed, identity=original.invocation_identity)


def test_source_projection_preserves_value_and_verified_identity() -> None:
    module = _projection()
    supply, node = _canonical_supply_and_node()
    invocation = module.project_reconciliation_node_inputs(node, (supply,), ())
    assert invocation.inputs[0] is supply.value
    assert invocation.input_identity_projection == (
        _source_projection(supply.value_identity),
    )


def test_typed_literal_identity_is_deterministic_and_type_sensitive() -> None:
    module = _projection()
    supply, node = _canonical_supply_and_node()
    boolean = replace(
        node,
        ordered_inputs=(TypedLiteralInputBinding(1, "bool", CanonicalBooleanValue(True)),),
    )
    integer = replace(
        node,
        ordered_inputs=(TypedLiteralInputBinding(1, "int", CanonicalIntegerValue(1)),),
    )
    first = module.project_reconciliation_node_inputs(boolean, (), ())
    second = module.project_reconciliation_node_inputs(boolean, (), ())
    changed = module.project_reconciliation_node_inputs(integer, (), ())
    assert first.invocation_identity == second.invocation_identity
    assert first.invocation_identity != changed.invocation_identity


def test_authority_value_identity_binds_payload_projection_identity() -> None:
    module = _projection()
    supply, node = _canonical_supply_and_node()
    payload_identity = "sha256:" + "a" * 64
    authority_node = replace(
        node,
        ordered_inputs=(
            AuthorityValueInputBinding(
                1,
                "identity",
                "sha256:" + "b" * 64,
                "sha256:" + "c" * 64,
                payload_identity,
            ),
        ),
    )
    invocation = module.project_reconciliation_node_inputs(authority_node, (), ())
    assert invocation.inputs == (payload_identity,)
    assert payload_identity in str(invocation.input_identity_projection)


def test_runtime_consumes_exact_inputs_and_receipt_binds_invocation_identity() -> None:
    module = importlib.import_module(
        "src.research.temporal_stability.reconciliation_execution_invocation"
    )
    source = inspect.getsource(module._execute_reconciliation_invocation)
    assert "invocation.inputs" in source
    assert "invocation.invocation_identity" in source
