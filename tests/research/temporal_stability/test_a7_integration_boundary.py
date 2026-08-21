from __future__ import annotations

import ast
from dataclasses import FrozenInstanceError, fields, is_dataclass, replace
import hashlib
import importlib
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
LEDGER = ROOT / (
    "results/generation_2_temporal_stability_reconciliation_semantics_"
    "closure_r6_ff5c553_5fa5f343/"
    "expanded_ledger_graphs.json"
)
BOUNDARY_PATH = ROOT / (
    "src/research/temporal_stability/a7_integration_boundary.py"
)
LEDGER_SHA256 = "c9888bc8fd323e104cd5672d83ffe6c03231f5e00c20160b07bb6d8b9c95fd48"
ARTIFACT_IDENTITY = "sha256:" + "a" * 64


def _module(name: str):
    return importlib.import_module(f"src.research.temporal_stability.{name}")


def _boundary_module():
    try:
        return _module("a7_integration_boundary")
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.4 reconciliation integration boundary is missing: {error}")


def _references() -> tuple[tuple[str, str, str], ...]:
    raw = LEDGER.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == LEDGER_SHA256
    ledger = json.loads(raw)
    return tuple(
        (item["ledger_item_id"], node["node_id"], node["primitive_id"])
        for item in ledger["items"]
        for node in item["exact_primitive_nodes"]
    )


def _inventory_identity() -> str:
    registry = _module("primitive_contract_registry")
    preimage = {
        "primitive_registry_version": registry.get_primitive_registry_version(),
        "registry_authority_identity": (
            registry.get_primitive_contract_authority_identity()
        ),
        "primitive_order": [
            contract.primitive_id.value
            for contract in registry.get_primitive_contracts()
        ],
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _registry_context():
    registry = _module("primitive_contract_registry")
    primitive_ids = tuple(
        contract.primitive_id.value for contract in registry.get_primitive_contracts()
    )
    binding = _module("primitive_registry_binding").bind_primitive_registry(
        primitive_ids,
        registry_version=registry.get_primitive_registry_version(),
        registry_authority_identity=(
            registry.get_primitive_contract_authority_identity()
        ),
        primitive_inventory_identity=_inventory_identity(),
    )
    artifact = _module("registry_attested_artifact").attest_registry_artifact(
        ARTIFACT_IDENTITY,
        primitive_ids=primitive_ids,
        registry_binding=binding,
    )
    return _module("attested_registry_consumer").consume_attested_registry_artifact(
        artifact
    )


def _ledger_plan():
    return _module(
        "attested_ledger_primitive_consumer"
    ).consume_attested_ledger_primitive_references(
        _references(), registry_context=_registry_context()
    )


def _ledger_inventory_identity(plan, primitive_inventory_identity: str) -> str:
    preimage = {
        "primitive_inventory_identity": primitive_inventory_identity,
        "references": [
            {
                "reconciliation_id": reconciliation_id,
                "node_id": node_id,
                "primitive_id": primitive_id,
            }
            for reconciliation_id, node_id, primitive_id in zip(
                plan.reconciliation_ids,
                plan.node_ids,
                plan.primitive_ids,
                strict=True,
            )
        ],
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _consume(*, ledger_plan=None, consumer_contract=None):
    return _boundary_module().consume_attested_ledger_plan_for_reconciliation(
        _ledger_plan() if ledger_plan is None else ledger_plan,
        consumer_contract=(
            _registry_context() if consumer_contract is None else consumer_contract
        ),
    )


def test_boundary_rejects_missing_attested_ledger_plan() -> None:
    module = _boundary_module()
    with pytest.raises((TypeError, ValueError)):
        module.consume_attested_ledger_plan_for_reconciliation(
            None, consumer_contract=_registry_context()
        )


def test_boundary_rejects_primitive_string_bypass() -> None:
    module = _boundary_module()
    with pytest.raises((TypeError, ValueError)):
        module.consume_attested_ledger_plan_for_reconciliation(
            ("COMPARE_SCALAR",), consumer_contract=_registry_context()
        )


def test_boundary_rejects_missing_registry_attestation() -> None:
    module = _boundary_module()
    with pytest.raises((TypeError, ValueError)):
        module.consume_attested_ledger_plan_for_reconciliation(
            _ledger_plan(), consumer_contract=None
        )


def test_boundary_rejects_unknown_primitive() -> None:
    plan = _ledger_plan()
    primitive_ids = ("UNKNOWN_PRIMITIVE",) + plan.primitive_ids[1:]
    with pytest.raises((KeyError, TypeError, ValueError)):
        _consume(ledger_plan=replace(plan, primitive_ids=primitive_ids))


def test_boundary_rejects_registry_identity_mismatch() -> None:
    plan = replace(_ledger_plan(), registry_version=2)
    with pytest.raises((TypeError, ValueError)):
        _consume(ledger_plan=plan)


def test_boundary_rejects_ledger_identity_mismatch() -> None:
    plan = replace(_ledger_plan(), ledger_inventory_identity="sha256:" + "0" * 64)
    with pytest.raises((TypeError, ValueError)):
        _consume(ledger_plan=plan)


def test_boundary_rejects_duplicate_node_identity() -> None:
    plan = _ledger_plan()
    node_ids = (plan.node_ids[0], plan.node_ids[0]) + plan.node_ids[2:]
    with pytest.raises((TypeError, ValueError)):
        _consume(ledger_plan=replace(plan, node_ids=node_ids))


def test_boundary_rejects_ordering_mutation() -> None:
    plan = _ledger_plan()
    right = next(
        index
        for index in range(1, len(plan.reconciliation_ids))
        if plan.reconciliation_ids[index]
        != plan.reconciliation_ids[index - 1]
    )
    left = right - 1

    reconciliation_ids = list(plan.reconciliation_ids)
    node_ids = list(plan.node_ids)
    primitive_ids = list(plan.primitive_ids)
    contracts = list(plan.contracts)
    for values in (reconciliation_ids, node_ids, primitive_ids, contracts):
        values[left], values[right] = values[right], values[left]

    mutated = replace(
        plan,
        reconciliation_ids=tuple(reconciliation_ids),
        node_ids=tuple(node_ids),
        primitive_ids=tuple(primitive_ids),
        contracts=tuple(contracts),
    )
    original_records = tuple(
        zip(
            plan.reconciliation_ids,
            plan.node_ids,
            plan.primitive_ids,
            plan.contracts,
            strict=True,
        )
    )
    mutated_records = tuple(
        zip(
            mutated.reconciliation_ids,
            mutated.node_ids,
            mutated.primitive_ids,
            mutated.contracts,
            strict=True,
        )
    )
    assert mutated != plan
    assert mutated_records != original_records
    assert mutated.ledger_inventory_identity == plan.ledger_inventory_identity
    assert len(mutated_records) == 317
    assert len(set(mutated.primitive_ids)) == 33
    assert len(set(zip(mutated.reconciliation_ids, mutated.node_ids))) == 317
    with pytest.raises((TypeError, ValueError)):
        _consume(ledger_plan=mutated)


def test_boundary_rejects_reordered_plan_with_recomputed_ledger_identity() -> None:
    plan = _ledger_plan()
    registry_context = _registry_context()
    right = next(
        index
        for index in range(1, len(plan.reconciliation_ids))
        if plan.reconciliation_ids[index]
        != plan.reconciliation_ids[index - 1]
    )
    left = right - 1

    reconciliation_ids = list(plan.reconciliation_ids)
    node_ids = list(plan.node_ids)
    primitive_ids = list(plan.primitive_ids)
    contracts = list(plan.contracts)
    for values in (reconciliation_ids, node_ids, primitive_ids, contracts):
        values[left], values[right] = values[right], values[left]

    reordered = replace(
        plan,
        reconciliation_ids=tuple(reconciliation_ids),
        node_ids=tuple(node_ids),
        primitive_ids=tuple(primitive_ids),
        contracts=tuple(contracts),
    )
    recomputed_identity = _ledger_inventory_identity(
        reordered, registry_context.primitive_inventory_identity
    )
    mutated = replace(
        reordered, ledger_inventory_identity=recomputed_identity
    )
    original_records = tuple(
        zip(
            plan.reconciliation_ids,
            plan.node_ids,
            plan.primitive_ids,
            plan.contracts,
            strict=True,
        )
    )
    mutated_records = tuple(
        zip(
            mutated.reconciliation_ids,
            mutated.node_ids,
            mutated.primitive_ids,
            mutated.contracts,
            strict=True,
        )
    )
    registry = _module("primitive_contract_registry")

    assert mutated != plan
    assert mutated_records != original_records
    assert set(mutated_records) == set(original_records)
    assert mutated.ledger_inventory_identity != plan.ledger_inventory_identity
    assert mutated.ledger_inventory_identity == _ledger_inventory_identity(
        mutated, registry_context.primitive_inventory_identity
    )
    assert len(mutated_records) == 317
    assert len(set(mutated.primitive_ids)) == 33
    assert len(set(zip(mutated.reconciliation_ids, mutated.node_ids))) == 317
    assert all(
        contract is registry.get_primitive_contract(primitive_id)
        for primitive_id, contract in zip(
            mutated.primitive_ids, mutated.contracts, strict=True
        )
    )
    with pytest.raises((TypeError, ValueError)):
        _consume(ledger_plan=mutated, consumer_contract=registry_context)


def test_boundary_preserves_canonical_contract_identity() -> None:
    registry = _module("primitive_contract_registry")
    context = _consume()
    assert all(
        contract is registry.get_primitive_contract(primitive_id)
        for primitive_id, contract in zip(
            context.primitive_ids, context.contracts, strict=True
        )
    )


def test_reconciliation_input_context_is_frozen_and_tuple_only() -> None:
    context = _consume()
    assert is_dataclass(context)
    assert context.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(context)) == (
        "registry_version",
        "registry_attestation_identity",
        "ledger_inventory_identity",
        "reconciliation_ids",
        "node_ids",
        "primitive_ids",
        "contracts",
    )
    assert all(
        type(value) is tuple
        for value in (
            context.reconciliation_ids,
            context.node_ids,
            context.primitive_ids,
            context.contracts,
        )
    )
    with pytest.raises(FrozenInstanceError):
        context.registry_version = 2


def test_boundary_has_no_execution_semantics() -> None:
    _boundary_module()
    source = BOUNDARY_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert not {
        "candidate",
        "evaluator",
        "executor",
        "reconciliation",
        "scoring",
        "strategy",
    } & imported
    assert "primitive_executor" not in source


def test_boundary_has_no_publication_or_logical_view_coupling() -> None:
    _boundary_module()
    source = BOUNDARY_PATH.read_text(encoding="utf-8")
    assert "ValidatedEdgeReport" not in source
    assert "PublicationPackageBuilder" not in source
    assert "SerializedPublication" not in source
    assert "logical_views" not in source
    assert "publication" not in source
