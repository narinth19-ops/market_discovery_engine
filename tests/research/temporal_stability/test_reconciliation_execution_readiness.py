from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, replace
import hashlib
import importlib
import inspect
import json
from pathlib import Path

import pytest

from src.research.temporal_stability.attested_ledger_primitive_consumer import (
    AttestedLedgerPrimitivePlan,
    consume_attested_ledger_primitive_references,
)
from src.research.temporal_stability.attested_registry_consumer import (
    AttestedRegistryConsumerContext,
    consume_attested_registry_artifact,
)
from src.research.temporal_stability.primitive_contract_domain import PrimitiveId
from src.research.temporal_stability.primitive_contract_registry import (
    get_primitive_contract_authority_identity,
    get_primitive_contracts,
    get_primitive_registry_version,
)
from src.research.temporal_stability.primitive_registry_binding import (
    bind_primitive_registry,
)
from src.research.temporal_stability.primitive_runtime_dispatch import (
    RuntimeDispatchRegistry,
    RuntimeImplementation,
    build_runtime_dispatch_registry,
)
from src.research.temporal_stability.registry_attested_artifact import (
    attest_registry_artifact,
)


ROOT = Path(__file__).resolve().parents[3]
LEDGER = ROOT / (
    "results/generation_2_temporal_stability_reconciliation_semantics_"
    "closure_r6_ff5c553_5fa5f343/expanded_ledger_graphs.json"
)
LEDGER_SHA256 = "c9888bc8fd323e104cd5672d83ffe6c03231f5e00c20160b07bb6d8b9c95fd48"
MODULE = "src.research.temporal_stability.reconciliation_execution_readiness"
PUBLIC_API = (
    "ReconciliationExecutionReadiness",
    "assess_reconciliation_execution_readiness",
)
FIELDS = (
    "registry_version",
    "registry_attestation_identity",
    "ledger_inventory_identity",
    "dispatch_version",
    "implementation_inventory_identity",
    "ordered_node_count",
    "required_primitive_ids",
    "implemented_primitive_ids",
    "missing_primitive_ids",
    "unavailable_node_identities",
    "ready",
    "readiness_identity",
)
ARTIFACT_IDENTITY = "sha256:" + "a" * 64


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A8 reconciliation readiness boundary is missing: {error}")


def _inventory_identity() -> str:
    preimage = {
        "primitive_registry_version": get_primitive_registry_version(),
        "registry_authority_identity": get_primitive_contract_authority_identity(),
        "primitive_order": [value.value for value in PrimitiveId],
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _registry_context() -> AttestedRegistryConsumerContext:
    primitive_ids = tuple(
        contract.primitive_id.value for contract in get_primitive_contracts()
    )
    binding = bind_primitive_registry(
        primitive_ids,
        registry_version=get_primitive_registry_version(),
        registry_authority_identity=get_primitive_contract_authority_identity(),
        primitive_inventory_identity=_inventory_identity(),
    )
    artifact = attest_registry_artifact(
        ARTIFACT_IDENTITY,
        primitive_ids=primitive_ids,
        registry_binding=binding,
    )
    return consume_attested_registry_artifact(artifact)


def _references() -> tuple[tuple[str, str, str], ...]:
    raw = LEDGER.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == LEDGER_SHA256
    ledger = json.loads(raw)
    return tuple(
        (item["ledger_item_id"], node["node_id"], node["primitive_id"])
        for item in ledger["items"]
        for node in item["exact_primitive_nodes"]
    )


def _ledger_plan() -> AttestedLedgerPrimitivePlan:
    return consume_attested_ledger_primitive_references(
        _references(),
        registry_context=_registry_context(),
    )


def _sentinel_handler(inputs: tuple[object, ...]) -> object:
    raise AssertionError("readiness must not invoke implementation handlers")


def _dispatch(
    primitive_ids: tuple[PrimitiveId, ...] = (PrimitiveId.INTEGER_ADD,),
    *,
    dispatch_version: int = 1,
) -> RuntimeDispatchRegistry:
    implementations = tuple(
        RuntimeImplementation(
            primitive_id=primitive_id,
            implementation_id=f"A8_{primitive_id.value}_V1",
            implementation_version=1,
            handler=_sentinel_handler,
        )
        for primitive_id in primitive_ids
    )
    return build_runtime_dispatch_registry(
        implementations,
        dispatch_version=dispatch_version,
    )


def _assess(
    *,
    ledger_plan: object | None = None,
    consumer_contract: object | None = None,
    dispatch: object | None = None,
):
    return _module().assess_reconciliation_execution_readiness(
        _ledger_plan() if ledger_plan is None else ledger_plan,
        consumer_contract=(
            _registry_context()
            if consumer_contract is None
            else consumer_contract
        ),
        dispatch=_dispatch() if dispatch is None else dispatch,
    )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_readiness_is_frozen_with_exact_fields() -> None:
    readiness = _assess()

    assert tuple(field.name for field in fields(readiness)) == FIELDS
    with pytest.raises(FrozenInstanceError):
        readiness.ready = True


@pytest.mark.parametrize(
    "overrides",
    (
        {"ledger_plan": object()},
        {"consumer_contract": object()},
        {"dispatch": object()},
    ),
)
def test_assessment_requires_exact_authority_inputs(
    overrides: dict[str, object],
) -> None:
    with pytest.raises(TypeError):
        _assess(**overrides)


def test_assessment_mandatorily_revalidates_integration_boundary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()
    calls: list[tuple[object, object]] = []

    def reject(plan: object, *, consumer_contract: object) -> object:
        calls.append((plan, consumer_contract))
        raise ValueError("integration boundary invoked")

    monkeypatch.setattr(
        module,
        "consume_attested_ledger_plan_for_reconciliation",
        reject,
    )
    with pytest.raises(ValueError, match="integration boundary invoked"):
        _assess()
    assert len(calls) == 1


def test_current_dispatch_is_deterministically_not_ready() -> None:
    readiness = _assess()
    canonical = tuple(PrimitiveId)
    required = tuple(value for value in canonical if value.value in _ledger_plan().primitive_ids)

    assert readiness.ordered_node_count == 317
    assert readiness.required_primitive_ids == required
    assert readiness.implemented_primitive_ids == tuple(
        value for value in required if value is PrimitiveId.INTEGER_ADD
    )
    assert readiness.missing_primitive_ids == tuple(
        value for value in required if value is not PrimitiveId.INTEGER_ADD
    )
    assert readiness.ready is False
    assert readiness.unavailable_node_identities


def test_unavailable_nodes_are_ledger_ordered_exact_triples() -> None:
    plan = _ledger_plan()
    readiness = _assess(ledger_plan=plan)
    expected = tuple(
        (reconciliation_id, node_id, PrimitiveId(primitive_id))
        for reconciliation_id, node_id, primitive_id in zip(
            plan.reconciliation_ids,
            plan.node_ids,
            plan.primitive_ids,
            strict=True,
        )
        if PrimitiveId(primitive_id) in readiness.missing_primitive_ids
    )

    assert readiness.unavailable_node_identities == expected
    assert all(type(value) is tuple and len(value) == 3 for value in expected)


def test_complete_dispatch_is_ready_without_invoking_handlers() -> None:
    readiness = _assess(dispatch=_dispatch(tuple(PrimitiveId)))

    assert readiness.implemented_primitive_ids == readiness.required_primitive_ids
    assert readiness.missing_primitive_ids == ()
    assert readiness.unavailable_node_identities == ()
    assert readiness.ready is True


def test_readiness_identity_is_deterministic() -> None:
    first = _assess()
    second = _assess()

    assert first is not second
    assert first == second
    assert first.readiness_identity == second.readiness_identity


def test_dispatch_metadata_changes_readiness_identity() -> None:
    first = _assess(dispatch=_dispatch(dispatch_version=1))
    second = _assess(dispatch=_dispatch(dispatch_version=2))

    assert first.implemented_primitive_ids == second.implemented_primitive_ids
    assert first.readiness_identity != second.readiness_identity


def test_registry_version_mismatch_fails_closed() -> None:
    dispatch = replace(_dispatch(), primitive_registry_version=2)

    with pytest.raises(ValueError, match="registry"):
        _assess(dispatch=dispatch)


def test_forged_ledger_plan_cannot_bypass_provenance_validation() -> None:
    plan = _ledger_plan()
    forged = replace(
        plan,
        ledger_inventory_identity="sha256:" + "0" * 64,
    )

    with pytest.raises(ValueError):
        _assess(ledger_plan=forged)


def test_caller_created_reconciliation_context_is_not_public_input() -> None:
    integration = importlib.import_module(
        "src.research.temporal_stability.a7_integration_boundary"
    )
    signature = inspect.signature(
        _module().assess_reconciliation_execution_readiness
    )

    assert "reconciliation_context" not in signature.parameters
    assert integration.AttestedReconciliationInputContext not in {
        parameter.annotation for parameter in signature.parameters.values()
    }


def test_carrier_rejects_noncanonical_or_inconsistent_facts() -> None:
    module = _module()
    readiness = _assess()
    values = {
        field.name: getattr(readiness, field.name)
        for field in fields(readiness)
    }

    for changes in (
        {"required_primitive_ids": list(readiness.required_primitive_ids)},
        {"required_primitive_ids": tuple(reversed(readiness.required_primitive_ids))},
        {"ready": 1},
        {"ready": True},
        {"readiness_identity": "sha256:" + "0" * 64},
    ):
        with pytest.raises((TypeError, ValueError)):
            module.ReconciliationExecutionReadiness(**(values | changes))


def test_boundary_has_no_execution_evidence_or_side_effect_ownership() -> None:
    source = inspect.getsource(_module())
    forbidden = (
        "execute_primitive(",
        ".handler(",
        "PrimitiveExecutionResult(",
        "PrimitiveExecutionAudit(",
        "PrimitiveExecutionTrace(",
        "PrimitiveExecutionEvidencePackage(",
        "export_execution_evidence(",
        "open(",
        "socket",
        "requests",
        "logging",
        "datetime",
        "time.time",
        "os.environ",
        "publication",
    )

    assert all(token not in source for token in forbidden)
