"""RED contract for the A9 attested reconciliation execution plan boundary."""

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
from src.research.temporal_stability.canonical_parameter_authority import (
    CanonicalParameterAuthority,
    build_canonical_parameter_authority,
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
from src.research.temporal_stability.registry_attested_artifact import (
    attest_registry_artifact,
)


ROOT = Path(__file__).resolve().parents[3]
R6 = ROOT / (
    "results/generation_2_temporal_stability_reconciliation_semantics_"
    "closure_r6_ff5c553_5fa5f343"
)
ATTESTED_LEDGER = ROOT / (
    "results/generation_2_temporal_stability_reconciliation_semantics_"
    "closure_r6_ff5c553_5fa5f343/expanded_ledger_graphs.json"
)
A1 = ROOT / (
    "results/generation_2_temporal_stability_"
    "a1_authoritative_source_contract_44bd7ded"
)
RENDER = ROOT / (
    "results/generation_2_temporal_stability_reconciliation_"
    "render_payload_invocation_authority_v1_ff5c553"
)
MODULE = (
    "src.research.temporal_stability."
    "attested_reconciliation_execution_plan"
)
PUBLIC_API = (
    "AttestedReconciliationExecutionPlan",
    "AuthorityValueInputBinding",
    "CanonicalBooleanValue",
    "CanonicalIntegerValue",
    "CanonicalMappingValue",
    "CanonicalNullValue",
    "CanonicalSequenceValue",
    "CanonicalUtf8StringValue",
    "PriorOutputBinding",
    "ReconciliationExecutionNode",
    "ReconciliationSourceBinding",
    "ReconciliationTerminalBinding",
    "SourceInputBinding",
    "TypedLiteralInputBinding",
    "build_attested_reconciliation_execution_plan",
)
FIELD_INVENTORIES = {
    "CanonicalNullValue": (),
    "CanonicalBooleanValue": ("value",),
    "CanonicalIntegerValue": ("value",),
    "CanonicalUtf8StringValue": ("value",),
    "CanonicalSequenceValue": ("items",),
    "CanonicalMappingValue": ("entries",),
    "SourceInputBinding": ("input_ordinal", "source_binding_identity"),
    "PriorOutputBinding": (
        "input_ordinal",
        "producer_node_id",
        "output_binding",
    ),
    "TypedLiteralInputBinding": (
        "input_ordinal",
        "declared_type",
        "value",
    ),
    "AuthorityValueInputBinding": (
        "input_ordinal",
        "declared_type",
        "authority_identity",
        "binding_identity",
        "payload_projection_identity",
    ),
    "ReconciliationExecutionNode": (
        "reconciliation_id",
        "node_id",
        "primitive_id",
        "primitive_contract_version",
        "ordered_inputs",
        "canonical_parameters",
        "output_binding",
        "output_type",
    ),
    "ReconciliationSourceBinding": (
        "reconciliation_id",
        "node_id",
        "input_ordinal",
        "source_id",
        "source_contract_id",
        "expected_state_kind",
        "required_members",
        "required_fields",
        "availability_semantics",
        "source_binding_identity",
    ),
    "ReconciliationTerminalBinding": (
        "reconciliation_id",
        "producer_node_id",
        "terminal_output_binding",
        "observed_type",
    ),
    "AttestedReconciliationExecutionPlan": (
        "plan_version",
        "registry_version",
        "registry_attestation_identity",
        "primitive_inventory_identity",
        "ledger_inventory_identity",
        "expanded_ledger_graph_identity",
        "ledger_primitive_bindings_identity",
        "source_authority_identity",
        "primitive_contract_authority_identity",
        "render_payload_authority_identity",
        "source_bindings",
        "nodes",
        "terminal_bindings",
        "plan_identity",
    ),
}
EXPECTED_IDENTITIES = {
    "expanded_ledger_graph_identity": (
        "sha256:c9888bc8fd323e104cd5672d83ffe6c03231f5e00c20160b07bb6d8b9c95fd48"
    ),
    "ledger_primitive_bindings_identity": (
        "sha256:79eb31eec3488622dddaf1558ea0fb8a186ba8cb9933dafa005ea374e5d7bcf0"
    ),
    "source_authority_identity": (
        "sha256:83bedcfe702e0ba4c571e147400b2e6ab285d3cc77551421f3d725c0153893f2"
    ),
    "primitive_contract_authority_identity": (
        "sha256:7e0be3b0089629ff0b55678ea89f6da61f365eefbd7ca73cafb448a5f3ddddf2"
    ),
    "render_payload_authority_identity": (
        "sha256:ecb8fc7d242f84d98577b9f44aac8068d140ca188e76e26da03b2999ae98c102"
    ),
}
ARTIFACT_IDENTITY = "sha256:" + "a" * 64
CANONICAL_PARAMETER_DECISION_BASIS = (
    "METHODOLOGY_RENDER_EQUIVALENCE_REQUIRED",
    "EXECUTIVE_RENDER_EQUIVALENCE_REQUIRED",
    "BOTH_CHECKS_REQUIRED_FOR_RECONCILIATION_SUCCESS",
)
_MISSING = object()


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A9 attested execution-plan boundary is missing: {error}")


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


def _authority_bytes() -> dict[str, bytes]:
    return {
        "expanded_ledger_graph_artifact": (
            R6 / "expanded_ledger_graphs.json"
        ).read_bytes(),
        "ledger_primitive_bindings_artifact": (
            R6 / "a7_ledger_primitive_bindings.json"
        ).read_bytes(),
        "source_authority_artifact": (
            A1 / "authoritative_source_contract.json"
        ).read_bytes(),
        "primitive_contract_authority_artifact": (
            R6 / "closed_primitive_contracts.json"
        ).read_bytes(),
        "render_payload_authority_artifact": (
            RENDER / "reconciliation_render_payload_invocation_bindings.json"
        ).read_bytes(),
    }


def _references() -> tuple[tuple[str, str, str], ...]:
    ledger = json.loads(ATTESTED_LEDGER.read_bytes())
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


def _canonical_parameter_authority() -> CanonicalParameterAuthority:
    return build_canonical_parameter_authority(
        canonical_value=2,
        semantic_intent="RENDER_INTEGRITY_EVIDENCE_GATE",
        decision_basis=CANONICAL_PARAMETER_DECISION_BASIS,
        source_ledger_authority_identity=(
            EXPECTED_IDENTITIES["expanded_ledger_graph_identity"]
        ),
        primitive_contract_authority_identity=(
            EXPECTED_IDENTITIES["primitive_contract_authority_identity"]
        ),
    )


def _build(
    *,
    canonical_parameter_authority: object = _MISSING,
    **overrides: object,
):
    module = _module()
    arguments: dict[str, object] = {
        "ledger_plan": _ledger_plan(),
        "consumer_contract": _registry_context(),
        "canonical_parameter_authority": (
            _canonical_parameter_authority()
            if canonical_parameter_authority is _MISSING
            else canonical_parameter_authority
        ),
        **_authority_bytes(),
    }
    arguments.update(overrides)
    ledger_plan = arguments.pop("ledger_plan")
    return module.build_attested_reconciliation_execution_plan(
        ledger_plan,
        **arguments,
    )


def _all_inputs(plan: object) -> tuple[object, ...]:
    return tuple(value for node in plan.nodes for value in node.ordered_inputs)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_all_carriers_are_frozen_dataclasses_with_exact_fields() -> None:
    module = _module()
    plan = _build()

    for name, expected in FIELD_INVENTORIES.items():
        carrier = getattr(module, name)
        assert tuple(field.name for field in fields(carrier)) == expected

    with pytest.raises(FrozenInstanceError):
        plan.plan_version = 2


def test_canonical_invocation_value_domain_is_closed_and_immutable() -> None:
    module = _module()
    null = module.CanonicalNullValue()
    boolean = module.CanonicalBooleanValue(True)
    integer = module.CanonicalIntegerValue(7)
    string = module.CanonicalUtf8StringValue("value")
    sequence = module.CanonicalSequenceValue((integer, string))
    mapping = module.CanonicalMappingValue((("key", sequence),))

    assert tuple(type(value) for value in (null, boolean, integer, string)) == (
        module.CanonicalNullValue,
        module.CanonicalBooleanValue,
        module.CanonicalIntegerValue,
        module.CanonicalUtf8StringValue,
    )
    assert mapping.entries == (("key", sequence),)
    for invalid in (None, 1.0, b"bytes", [], {}, set(), object()):
        with pytest.raises((TypeError, ValueError)):
            module.CanonicalSequenceValue((invalid,))
    with pytest.raises(TypeError):
        module.CanonicalSequenceValue([integer])
    with pytest.raises((TypeError, ValueError)):
        module.CanonicalMappingValue((("duplicate", integer), ("duplicate", integer)))


def test_input_binding_domain_is_exactly_four_closed_kinds() -> None:
    module = _module()
    plan = _build()
    inputs = _all_inputs(plan)
    allowed = {
        module.SourceInputBinding,
        module.PriorOutputBinding,
        module.TypedLiteralInputBinding,
        module.AuthorityValueInputBinding,
    }

    assert {type(value) for value in inputs} == allowed
    assert all(type(value) in allowed for value in inputs)
    assert len(inputs) == 358


def test_builder_mandatorily_revalidates_existing_reconciliation_authority(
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
        _build()
    assert len(calls) == 1


def test_exact_five_authorities_are_bound_to_the_plan() -> None:
    plan = _build()

    assert {
        name: getattr(plan, name) for name in EXPECTED_IDENTITIES
    } == EXPECTED_IDENTITIES


def test_plan_coverage_and_input_partition_are_exact() -> None:
    module = _module()
    plan = _build()
    inputs = _all_inputs(plan)

    assert len({node.reconciliation_id for node in plan.nodes}) == 65
    assert len(plan.nodes) == 317
    assert len(inputs) == 358
    assert len(plan.source_bindings) == 100
    assert len(plan.terminal_bindings) == 65
    assert sum(type(value) is module.SourceInputBinding for value in inputs) == 100
    assert sum(type(value) is module.PriorOutputBinding for value in inputs) == 254
    assert sum(type(value) is module.TypedLiteralInputBinding for value in inputs) == 2
    assert sum(type(value) is module.AuthorityValueInputBinding for value in inputs) == 2


def test_source_bindings_are_exact_and_a1_contract_bound() -> None:
    plan = _build()
    source_ids = {
        contract["id"]
        for contract in json.loads(
            _authority_bytes()["source_authority_artifact"]
        )["contracts"]
    }

    assert len({value.source_binding_identity for value in plan.source_bindings}) == 100
    assert all(value.source_contract_id in source_ids for value in plan.source_bindings)
    assert all(type(value.required_members) is tuple for value in plan.source_bindings)
    assert all(type(value.required_fields) is tuple for value in plan.source_bindings)


def test_prior_outputs_resolve_in_namespace_and_precede_consumers() -> None:
    module = _module()
    plan = _build()
    by_reconciliation: dict[str, list[object]] = {}
    for node in plan.nodes:
        by_reconciliation.setdefault(node.reconciliation_id, []).append(node)

    for nodes in by_reconciliation.values():
        ordinal = {node.node_id: index for index, node in enumerate(nodes)}
        outputs = {node.output_binding: node for node in nodes}
        for consumer in nodes:
            for value in consumer.ordered_inputs:
                if type(value) is module.PriorOutputBinding:
                    producer = outputs[value.output_binding]
                    assert producer.node_id == value.producer_node_id
                    assert ordinal[producer.node_id] < ordinal[consumer.node_id]


def test_typed_literals_are_the_two_exact_ordered_year_sequences() -> None:
    module = _module()
    literals = tuple(
        value
        for value in _all_inputs(_build())
        if type(value) is module.TypedLiteralInputBinding
    )
    expected = tuple(range(2016, 2027))

    assert len(literals) == 2
    assert all(value.input_ordinal == 2 for value in literals)
    assert all(value.declared_type == "OrderedSequence<Integer>" for value in literals)
    assert all(
        tuple(member.value for member in value.value.items) == expected
        for value in literals
    )


def test_render_authority_bindings_and_identities_are_exact() -> None:
    module = _module()
    values = tuple(
        value
        for value in _all_inputs(_build())
        if type(value) is module.AuthorityValueInputBinding
    )

    assert tuple(value.binding_identity for value in values) == (
        "sha256:4b4ef529938b371118cf65ab665bf5df9af4ae19c7b379f900f30609e6b98b05",
        "sha256:565863076512477d848d1c76f11b9dea05124922862a88c9409ff731e3ec390c",
    )
    assert tuple(value.payload_projection_identity for value in values) == (
        "sha256:cab17f96d0968ef052dab80906129d45ad38d88739f003eac44884fa50806449",
        "sha256:f51ac58ff6da06bd49c2a8bf5a1a1b439de2acdc8d944cfc54701c01faf18147",
    )
    assert all(
        value.authority_identity
        == EXPECTED_IDENTITIES["render_payload_authority_identity"]
        for value in values
    )


def test_parameters_are_canonical_and_legacy_parameters_do_not_escape() -> None:
    module = _module()
    plan = _build()

    assert all(
        type(node.canonical_parameters) is module.CanonicalMappingValue
        for node in plan.nodes
    )
    assert not any(
        hasattr(node, name)
        for node in plan.nodes
        for name in ("typed_parameters", "legacy_parameters")
    )


def test_boolean_all_minimum_inputs_resolves_from_canonical_parameter_authority() -> None:
    module = _module()
    node = next(
        node
        for node in _build().nodes
        if (node.reconciliation_id, node.node_id, node.primitive_id)
        == ("RECON_038", "n08_boolean_all", PrimitiveId.BOOLEAN_ALL)
    )

    assert node.canonical_parameters == module.CanonicalMappingValue(
        (("minimum_inputs", module.CanonicalIntegerValue(2)),)
    )


def test_missing_canonical_parameter_authority_fails_closed() -> None:
    module = _module()
    arguments: dict[str, object] = {
        "consumer_contract": _registry_context(),
        **_authority_bytes(),
    }

    with pytest.raises(TypeError):
        module.build_attested_reconciliation_execution_plan(
            _ledger_plan(),
            **arguments,
        )


def test_historical_parameter_registry_is_not_executable_authority() -> None:
    with pytest.raises(TypeError):
        _build(historical_parameter_registry={"minimum_inputs": 2})


def test_forged_canonical_parameter_authority_fails_closed() -> None:
    authority = _canonical_parameter_authority()
    forged = object.__new__(CanonicalParameterAuthority)
    for name in (
        "authority_kind",
        "schema_version",
        "authority_version",
        "source_ledger_authority_identity",
        "primitive_contract_authority_identity",
        "bindings",
        "authority_identity",
    ):
        object.__setattr__(forged, name, getattr(authority, name))
    object.__setattr__(forged, "authority_identity", "sha256:" + "0" * 64)

    with pytest.raises(ValueError):
        _build(canonical_parameter_authority=forged)


def test_plan_identity_binds_canonical_parameter_value() -> None:
    module = _module()
    plan = _build()
    node_index = next(
        index
        for index, node in enumerate(plan.nodes)
        if (node.reconciliation_id, node.node_id)
        == ("RECON_038", "n08_boolean_all")
    )
    changed_node = replace(
        plan.nodes[node_index],
        canonical_parameters=module.CanonicalMappingValue(
            (("minimum_inputs", module.CanonicalIntegerValue(1)),)
        ),
    )
    changed_nodes = (
        plan.nodes[:node_index] + (changed_node,) + plan.nodes[node_index + 1 :]
    )

    with pytest.raises(ValueError, match="plan identity mismatch"):
        replace(plan, nodes=changed_nodes)


def test_outputs_are_unique_and_terminals_resolve_without_evaluation() -> None:
    plan = _build()
    nodes_by_reconciliation: dict[str, list[object]] = {}
    for node in plan.nodes:
        nodes_by_reconciliation.setdefault(node.reconciliation_id, []).append(node)

    for reconciliation_id, nodes in nodes_by_reconciliation.items():
        outputs = [node.output_binding for node in nodes]
        assert len(outputs) == len(set(outputs))
        terminal = next(
            value
            for value in plan.terminal_bindings
            if value.reconciliation_id == reconciliation_id
        )
        producer = next(
            node for node in nodes if node.output_binding == terminal.terminal_output_binding
        )
        assert terminal.producer_node_id == producer.node_id
    assert not any(
        hasattr(value, "pass_condition") or hasattr(value, "expected_value")
        for value in plan.terminal_bindings
    )


def test_plan_identity_is_deterministic() -> None:
    first = _build()
    second = _build()

    assert first is not second
    assert first == second
    assert first.plan_identity == second.plan_identity
    assert first.plan_identity.startswith("sha256:")
    assert len(first.plan_identity) == 71


@pytest.mark.parametrize("authority_name", tuple(_authority_bytes()))
def test_missing_altered_or_wrong_authority_fails_closed(authority_name: str) -> None:
    original = _authority_bytes()[authority_name]
    for invalid in (b"", original + b" ", object()):
        with pytest.raises((TypeError, ValueError)):
            _build(**{authority_name: invalid})


def test_forged_ledger_plan_and_consumer_context_fail_closed() -> None:
    plan = _ledger_plan()
    forged_plan = replace(plan, ledger_inventory_identity="sha256:" + "0" * 64)
    consumer = _registry_context()
    forged_consumer = replace(
        consumer,
        attestation_identity="sha256:" + "0" * 64,
    )

    with pytest.raises(ValueError):
        _build(ledger_plan=forged_plan)
    with pytest.raises(ValueError):
        _build(consumer_contract=forged_consumer)


def test_render_authority_rejects_inference_runtime_values_and_normalization() -> None:
    raw = json.loads(_authority_bytes()["render_payload_authority_artifact"])
    mutations = []
    inferred = json.loads(json.dumps(raw))
    inferred["bindings"][0]["authority_reference"]["selector_value"].pop(
        "json_pointer"
    )
    mutations.append(inferred)
    runtime_value = json.loads(json.dumps(raw))
    runtime_value["bindings"][0]["runtime_payload"] = {
        "methodology.run_id": "sha256:" + "0" * 64
    }
    mutations.append(runtime_value)
    normalized = json.loads(json.dumps(raw))
    normalized["bindings"][1]["value_projection"]["normalization"] = "SORT_ROWS"
    mutations.append(normalized)

    for mutation in mutations:
        encoded = json.dumps(mutation, ensure_ascii=False, indent=2).encode() + b"\n"
        with pytest.raises(ValueError):
            _build(render_payload_authority_artifact=encoded)


def test_builder_has_no_dispatch_execution_or_output_side_effect_api() -> None:
    signature = inspect.signature(
        _module().build_attested_reconciliation_execution_plan
    )
    prohibited = {
        "dispatch",
        "handler",
        "execution_result",
        "audit",
        "trace",
        "evidence",
        "output_path",
        "publication",
    }

    assert prohibited.isdisjoint(signature.parameters)


def test_builder_does_not_access_filesystem_or_runtime_boundaries(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    def prohibited(*args: object, **kwargs: object) -> object:
        raise AssertionError("A9 plan construction crossed a prohibited boundary")

    for name in (
        "execute_primitive",
        "build_runtime_dispatch_registry",
        "PrimitiveExecutionResult",
        "PrimitiveExecutionAudit",
        "PrimitiveExecutionTrace",
        "PrimitiveExecutionEvidencePackage",
        "open",
    ):
        if hasattr(module, name):
            monkeypatch.setattr(module, name, prohibited)

    plan = _build()
    assert len(plan.nodes) == 317
