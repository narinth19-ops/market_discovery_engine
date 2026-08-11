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
    "results/generation_2_temporal_stability_reconciliation_semantics_closure_r2_ff5c553/"
    "expanded_ledger_graphs.json"
)
CONSUMER_PATH = ROOT / (
    "src/research/temporal_stability/attested_ledger_primitive_consumer.py"
)
LEDGER_SHA256 = "5a144be6ba931374faa28ccc3b548ebaf4c01b45d203c53619968ab5aa917c46"
ARTIFACT_IDENTITY = "sha256:" + "a" * 64


def _ledger() -> dict[str, object]:
    raw = LEDGER.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == LEDGER_SHA256
    return json.loads(raw)


def _references() -> tuple[tuple[str, str, str], ...]:
    return tuple(
        (item["ledger_item_id"], node["node_id"], node["primitive_id"])
        for item in _ledger()["items"]
        for node in item["exact_primitive_nodes"]
    )


def _registry():
    return importlib.import_module(
        "src.research.temporal_stability.primitive_contract_registry"
    )


def _binding_module():
    return importlib.import_module(
        "src.research.temporal_stability.primitive_registry_binding"
    )


def _artifact_module():
    return importlib.import_module(
        "src.research.temporal_stability.registry_attested_artifact"
    )


def _context_module():
    return importlib.import_module(
        "src.research.temporal_stability.attested_registry_consumer"
    )


def _consumer_module():
    try:
        return importlib.import_module(
            "src.research.temporal_stability.attested_ledger_primitive_consumer"
        )
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.3 ledger primitive consumer is missing: {error}")


def _inventory_identity() -> str:
    registry = _registry()
    preimage = {
        "primitive_registry_version": registry.get_primitive_registry_version(),
        "registry_authority_identity": (
            registry.get_primitive_contract_authority_identity()
        ),
        "primitive_order": [
            value.primitive_id.value for value in registry.get_primitive_contracts()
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
    registry = _registry()
    primitive_ids = tuple(value.primitive_id.value for value in registry.get_primitive_contracts())
    binding = _binding_module().bind_primitive_registry(
        primitive_ids,
        registry_version=registry.get_primitive_registry_version(),
        registry_authority_identity=(
            registry.get_primitive_contract_authority_identity()
        ),
        primitive_inventory_identity=_inventory_identity(),
    )
    attested = _artifact_module().attest_registry_artifact(
        ARTIFACT_IDENTITY,
        primitive_ids=primitive_ids,
        registry_binding=binding,
    )
    return _context_module().consume_attested_registry_artifact(attested)


def _ledger_inventory_identity(
    references: tuple[tuple[str, str, str], ...] | None = None,
) -> str:
    values = _references() if references is None else references
    preimage = {
        "primitive_inventory_identity": _inventory_identity(),
        "references": [
            {
                "reconciliation_id": reconciliation_id,
                "node_id": node_id,
                "primitive_id": primitive_id,
            }
            for reconciliation_id, node_id, primitive_id in values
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


def _consume(
    references: object | None = None,
    *,
    registry_context: object | None = None,
):
    return _consumer_module().consume_attested_ledger_primitive_references(
        _references() if references is None else references,
        registry_context=(
            _registry_context() if registry_context is None else registry_context
        ),
    )


def test_consumer_requires_exact_attested_registry_context() -> None:
    module = _consumer_module()
    with pytest.raises((TypeError, ValueError)):
        module.consume_attested_ledger_primitive_references(
            _references(), registry_context=None
        )
    with pytest.raises((TypeError, ValueError)):
        module.consume_attested_ledger_primitive_references(
            _references(), registry_context={"primitive_ids": tuple()}
        )


def test_consumer_rejects_primitive_string_only_ledger_input() -> None:
    module = _consumer_module()
    with pytest.raises((TypeError, ValueError)):
        module.consume_attested_ledger_primitive_references(
            [{"primitive_id": "COMPARE_SCALAR"}],
            registry_context=_registry_context(),
        )
    with pytest.raises(TypeError):
        module.consume_attested_ledger_primitive_references(_references())


def test_consumer_resolves_all_ledger_references_through_registry() -> None:
    registry = _registry()
    plan = _consume()
    assert len(plan.primitive_ids) == len(plan.contracts) == 317
    assert len(set(plan.primitive_ids)) == 31
    assert all(
        contract is registry.get_primitive_contract(primitive_id)
        for primitive_id, contract in zip(
            plan.primitive_ids, plan.contracts, strict=True
        )
    )


def test_consumer_preserves_ordered_ledger_node_identity() -> None:
    plan = _consume()
    expected = _references()
    assert plan.reconciliation_ids == tuple(value[0] for value in expected)
    assert plan.node_ids == tuple(value[1] for value in expected)
    assert plan.primitive_ids == tuple(value[2] for value in expected)


def test_consumer_rejects_unknown_primitive_identifier() -> None:
    values = list(_references())
    values[0] = (values[0][0], values[0][1], "UNKNOWN_PRIMITIVE")
    with pytest.raises((KeyError, ValueError)):
        _consume(tuple(values))


def test_consumer_rejects_duplicate_node_identity() -> None:
    values = list(_references())
    values[1] = (values[0][0], values[0][1], values[1][2])
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _consume(tuple(values))


@pytest.mark.parametrize("inventory", ("incomplete", "extra"))
def test_consumer_rejects_incomplete_or_extra_inventory(inventory: str) -> None:
    values = _references()
    malformed = (
        values[:-1]
        if inventory == "incomplete"
        else values + (("RECON_999", "n999", "COUNT_ROWS"),)
    )
    assert len(malformed) in {316, 318}
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _consume(malformed)


def test_plan_preserves_canonical_contract_identity() -> None:
    registry = _registry()
    plan = _consume()
    assert all(
        contract is registry.get_primitive_contract(primitive_id)
        for primitive_id, contract in zip(
            plan.primitive_ids, plan.contracts, strict=True
        )
    )


def test_consumer_rejects_altered_but_equal_context_contracts() -> None:
    context = _registry_context()
    copied = tuple(replace(contract) for contract in context.contracts)
    assert copied == context.contracts
    assert all(
        left is not right
        for left, right in zip(copied, context.contracts, strict=True)
    )
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _consume(registry_context=replace(context, contracts=copied))


def test_plan_binds_historical_ledger_as_exact_registry_subset() -> None:
    registry = _registry()
    plan = _consume()
    ledger_inventory = set(plan.primitive_ids)
    registry_inventory = {
        value.primitive_id.value
        for value in registry.get_primitive_contracts()
    }

    assert len(plan.primitive_ids) == 317
    assert len(ledger_inventory) == 31
    assert ledger_inventory < registry_inventory
    assert registry_inventory - ledger_inventory == {
        "LOAD_VALIDATED_MANIFEST_TREE"
    }


def test_ledger_inventory_identity_is_deterministic_and_exact() -> None:
    left = _consume()
    right = _consume()
    assert left == right
    assert left is not right
    assert left.ledger_inventory_identity == _ledger_inventory_identity()


@pytest.mark.parametrize(
    "field,replacement",
    (
        ("registry_version", 2),
        ("registry_authority_identity", "sha256:" + "1" * 64),
        ("primitive_inventory_identity", "sha256:" + "2" * 64),
        ("attestation_identity", "sha256:" + "3" * 64),
    ),
)
def test_consumer_rejects_stale_registry_context(
    field: str, replacement: object,
) -> None:
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        _consume(registry_context=replace(_registry_context(), **{field: replacement}))


def test_plan_is_frozen_and_contains_only_tuple_collections() -> None:
    plan = _consume()
    assert is_dataclass(plan)
    assert plan.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(plan)) == (
        "registry_version",
        "registry_authority_identity",
        "primitive_inventory_identity",
        "ledger_inventory_identity",
        "reconciliation_ids",
        "node_ids",
        "primitive_ids",
        "contracts",
    )
    assert all(
        type(value) is tuple
        for value in (
            plan.reconciliation_ids,
            plan.node_ids,
            plan.primitive_ids,
            plan.contracts,
        )
    )
    with pytest.raises(FrozenInstanceError):
        plan.registry_version = 2


def test_production_consumer_has_no_io_or_execution_dependencies() -> None:
    _consumer_module()
    source = CONSUMER_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    calls = {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert not {"os", "pathlib", "socket", "requests", "urllib"} & imported
    assert not {"open", "exec", "eval"} & calls
    assert "json.load" not in source
    assert "expanded_ledger_graphs.json" not in source
    assert "primitive_executor" not in source
