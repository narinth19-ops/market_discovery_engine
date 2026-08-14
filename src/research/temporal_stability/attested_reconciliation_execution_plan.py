"""Immutable invocation authority for the attested reconciliation ledger."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .a7_integration_boundary import (
    consume_attested_ledger_plan_for_reconciliation,
)
from .attested_ledger_primitive_consumer import AttestedLedgerPrimitivePlan
from .attested_registry_consumer import AttestedRegistryConsumerContext
from .canonical_parameter_authority import (
    CanonicalParameterAuthority,
    CanonicalParameterBinding,
    build_canonical_parameter_authority,
)
from .primitive_contract_domain import PrimitiveContract, PrimitiveId


__all__ = (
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


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_EXPECTED = {
    "expanded_ledger_graph_identity": "sha256:78f882ef0ba96db5a81dd55f4dab6d05ffb545dc4ab269faa04beb99af9f0fd4",
    "ledger_primitive_bindings_identity": "sha256:cb5e63a42cd7fdfd0b03225fff9c17248100f183cc4d55af2a91397b88b07b76",
    "source_authority_identity": "sha256:83bedcfe702e0ba4c571e147400b2e6ab285d3cc77551421f3d725c0153893f2",
    "primitive_contract_authority_identity": "sha256:3ae17514ef4f080825bd588086d487f12ca5684967a4be31707e12aae991e8c3",
    "render_payload_authority_identity": "sha256:ecb8fc7d242f84d98577b9f44aac8068d140ca188e76e26da03b2999ae98c102",
}
_EXPECTED_LEDGER_IDENTITY = (
    "sha256:2410a517e3a7a9e27d26a40092131612d90b87f99423cfc7455e41b534381cee"
)
_CANONICAL_PARAMETER_AUTHORITY = build_canonical_parameter_authority(
    canonical_value=2,
    semantic_intent="RENDER_INTEGRITY_EVIDENCE_GATE",
    decision_basis=(
        "METHODOLOGY_RENDER_EQUIVALENCE_REQUIRED",
        "EXECUTIVE_RENDER_EQUIVALENCE_REQUIRED",
        "BOTH_CHECKS_REQUIRED_FOR_RECONCILIATION_SUCCESS",
    ),
    source_ledger_authority_identity=_EXPECTED["expanded_ledger_graph_identity"],
    primitive_contract_authority_identity=(
        _EXPECTED["primitive_contract_authority_identity"]
    ),
)


def _string(value: object, name: str) -> str:
    if type(value) is not str:
        raise TypeError(f"{name} must be an exact str")
    if not value:
        raise ValueError(f"{name} must be nonempty")
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError(f"{name} must be valid UTF-8") from error
    return value


def _positive(value: object, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an exact int")
    if value <= 0:
        raise ValueError(f"{name} must be positive")
    return value


def _identity(value: object, name: str) -> str:
    if type(value) is not str:
        raise TypeError(f"{name} must be an exact str")
    if _IDENTITY.fullmatch(value) is None:
        raise ValueError(f"{name} must be a prefixed SHA-256 identity")
    return value


def _tuple(value: object, name: str) -> tuple[object, ...]:
    if type(value) is not tuple:
        raise TypeError(f"{name} must be an exact tuple")
    return value


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _hash_projection(value: object) -> str:
    return "sha256:" + hashlib.sha256(_canonical_bytes(value)).hexdigest()


@dataclass(frozen=True)
class CanonicalNullValue:
    pass


@dataclass(frozen=True)
class CanonicalBooleanValue:
    value: bool

    def __post_init__(self) -> None:
        if type(self.value) is not bool:
            raise TypeError("value must be an exact bool")


@dataclass(frozen=True)
class CanonicalIntegerValue:
    value: int

    def __post_init__(self) -> None:
        if type(self.value) is not int:
            raise TypeError("value must be an exact int")


@dataclass(frozen=True)
class CanonicalUtf8StringValue:
    value: str

    def __post_init__(self) -> None:
        _string(self.value, "value")


def _is_canonical_value(value: object) -> bool:
    return type(value) in {
        CanonicalNullValue,
        CanonicalBooleanValue,
        CanonicalIntegerValue,
        CanonicalUtf8StringValue,
        CanonicalSequenceValue,
        CanonicalMappingValue,
    }


@dataclass(frozen=True)
class CanonicalSequenceValue:
    items: tuple[object, ...]

    def __post_init__(self) -> None:
        _tuple(self.items, "items")
        if any(not _is_canonical_value(item) for item in self.items):
            raise TypeError("items contain an unsupported canonical value")


@dataclass(frozen=True)
class CanonicalMappingValue:
    entries: tuple[tuple[str, object], ...]

    def __post_init__(self) -> None:
        _tuple(self.entries, "entries")
        keys: list[str] = []
        for entry in self.entries:
            if type(entry) is not tuple or len(entry) != 2:
                raise TypeError("entries must contain exact key/value tuples")
            key, value = entry
            keys.append(_string(key, "mapping key"))
            if not _is_canonical_value(value):
                raise TypeError("mapping contains an unsupported canonical value")
        if len(keys) != len(set(keys)):
            raise ValueError("mapping keys must be unique")


CanonicalInvocationValue = (
    CanonicalNullValue
    | CanonicalBooleanValue
    | CanonicalIntegerValue
    | CanonicalUtf8StringValue
    | CanonicalSequenceValue
    | CanonicalMappingValue
)


@dataclass(frozen=True)
class SourceInputBinding:
    input_ordinal: int
    source_binding_identity: str

    def __post_init__(self) -> None:
        _positive(self.input_ordinal, "input_ordinal")
        _identity(self.source_binding_identity, "source_binding_identity")


@dataclass(frozen=True)
class PriorOutputBinding:
    input_ordinal: int
    producer_node_id: str
    output_binding: str

    def __post_init__(self) -> None:
        _positive(self.input_ordinal, "input_ordinal")
        _string(self.producer_node_id, "producer_node_id")
        _string(self.output_binding, "output_binding")


@dataclass(frozen=True)
class TypedLiteralInputBinding:
    input_ordinal: int
    declared_type: str
    value: CanonicalInvocationValue

    def __post_init__(self) -> None:
        _positive(self.input_ordinal, "input_ordinal")
        _string(self.declared_type, "declared_type")
        if not _is_canonical_value(self.value):
            raise TypeError("value must belong to CanonicalInvocationValue")


@dataclass(frozen=True)
class AuthorityValueInputBinding:
    input_ordinal: int
    declared_type: str
    authority_identity: str
    binding_identity: str
    payload_projection_identity: str

    def __post_init__(self) -> None:
        _positive(self.input_ordinal, "input_ordinal")
        _string(self.declared_type, "declared_type")
        _identity(self.authority_identity, "authority_identity")
        _identity(self.binding_identity, "binding_identity")
        _identity(self.payload_projection_identity, "payload_projection_identity")


ReconciliationInputBinding = (
    SourceInputBinding
    | PriorOutputBinding
    | TypedLiteralInputBinding
    | AuthorityValueInputBinding
)


@dataclass(frozen=True)
class ReconciliationExecutionNode:
    reconciliation_id: str
    node_id: str
    primitive_id: PrimitiveId
    primitive_contract_version: int
    ordered_inputs: tuple[ReconciliationInputBinding, ...]
    canonical_parameters: CanonicalMappingValue
    output_binding: str
    output_type: str

    def __post_init__(self) -> None:
        _string(self.reconciliation_id, "reconciliation_id")
        _string(self.node_id, "node_id")
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be an exact PrimitiveId")
        _positive(self.primitive_contract_version, "primitive_contract_version")
        _tuple(self.ordered_inputs, "ordered_inputs")
        allowed = {
            SourceInputBinding,
            PriorOutputBinding,
            TypedLiteralInputBinding,
            AuthorityValueInputBinding,
        }
        if any(type(value) not in allowed for value in self.ordered_inputs):
            raise TypeError("ordered_inputs contains an unsupported binding")
        if tuple(value.input_ordinal for value in self.ordered_inputs) != tuple(
            range(1, len(self.ordered_inputs) + 1)
        ):
            raise ValueError("input ordinals must be contiguous")
        if type(self.canonical_parameters) is not CanonicalMappingValue:
            raise TypeError("canonical_parameters has the wrong carrier")
        _string(self.output_binding, "output_binding")
        _string(self.output_type, "output_type")


@dataclass(frozen=True)
class ReconciliationSourceBinding:
    reconciliation_id: str
    node_id: str
    input_ordinal: int
    source_id: str
    source_contract_id: str
    expected_state_kind: str
    required_members: tuple[str, ...]
    required_fields: tuple[str, ...]
    availability_semantics: str
    source_binding_identity: str

    def __post_init__(self) -> None:
        _string(self.reconciliation_id, "reconciliation_id")
        _string(self.node_id, "node_id")
        _positive(self.input_ordinal, "input_ordinal")
        _string(self.source_id, "source_id")
        _string(self.source_contract_id, "source_contract_id")
        _string(self.expected_state_kind, "expected_state_kind")
        for name in ("required_members", "required_fields"):
            values = _tuple(getattr(self, name), name)
            if any(type(value) is not str or not value for value in values):
                raise TypeError(f"{name} must contain nonempty strings")
            if len(values) != len(set(values)):
                raise ValueError(f"{name} contains duplicates")
        _string(self.availability_semantics, "availability_semantics")
        _identity(self.source_binding_identity, "source_binding_identity")


@dataclass(frozen=True)
class ReconciliationTerminalBinding:
    reconciliation_id: str
    producer_node_id: str
    terminal_output_binding: str
    observed_type: str

    def __post_init__(self) -> None:
        _string(self.reconciliation_id, "reconciliation_id")
        _string(self.producer_node_id, "producer_node_id")
        _string(self.terminal_output_binding, "terminal_output_binding")
        _string(self.observed_type, "observed_type")


@dataclass(frozen=True)
class AttestedReconciliationExecutionPlan:
    plan_version: int
    registry_version: int
    registry_attestation_identity: str
    primitive_inventory_identity: str
    ledger_inventory_identity: str
    expanded_ledger_graph_identity: str
    ledger_primitive_bindings_identity: str
    source_authority_identity: str
    primitive_contract_authority_identity: str
    render_payload_authority_identity: str
    source_bindings: tuple[ReconciliationSourceBinding, ...]
    nodes: tuple[ReconciliationExecutionNode, ...]
    terminal_bindings: tuple[ReconciliationTerminalBinding, ...]
    plan_identity: str

    @property
    def canonical_parameter_authority_identity(self) -> str:
        """Identity of the immutable node-parameter authority bound by this plan."""

        return _CANONICAL_PARAMETER_AUTHORITY.authority_identity

    def __post_init__(self) -> None:
        _positive(self.plan_version, "plan_version")
        _positive(self.registry_version, "registry_version")
        for name in (
            "registry_attestation_identity",
            "primitive_inventory_identity",
            "ledger_inventory_identity",
            "expanded_ledger_graph_identity",
            "ledger_primitive_bindings_identity",
            "source_authority_identity",
            "primitive_contract_authority_identity",
            "render_payload_authority_identity",
            "plan_identity",
        ):
            _identity(getattr(self, name), name)
        for name, carrier in (
            ("source_bindings", ReconciliationSourceBinding),
            ("nodes", ReconciliationExecutionNode),
            ("terminal_bindings", ReconciliationTerminalBinding),
        ):
            values = _tuple(getattr(self, name), name)
            if any(type(value) is not carrier for value in values):
                raise TypeError(f"{name} contains the wrong carrier")
        expected = _plan_identity(self)
        if self.plan_identity != expected:
            raise ValueError("plan identity mismatch")


def _reject_duplicate_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("JSON object contains duplicate keys")
        result[key] = value
    return result


def _document(raw: object, expected_identity: str, name: str) -> dict[str, object]:
    if type(raw) is not bytes:
        raise TypeError(f"{name} must be exact bytes")
    observed = "sha256:" + hashlib.sha256(raw).hexdigest()
    if observed != expected_identity:
        raise ValueError(f"{name} authority identity mismatch")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_reject_duplicate_pairs)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"{name} is not valid canonical JSON") from error
    if type(value) is not dict:
        raise ValueError(f"{name} must contain one JSON object")
    return value


def _canonical_value(value: object) -> CanonicalInvocationValue:
    if value is None:
        return CanonicalNullValue()
    if type(value) is bool:
        return CanonicalBooleanValue(value)
    if type(value) is int:
        return CanonicalIntegerValue(value)
    if type(value) is str:
        return CanonicalUtf8StringValue(value)
    if type(value) is list:
        return CanonicalSequenceValue(tuple(_canonical_value(item) for item in value))
    if type(value) is dict:
        return CanonicalMappingValue(
            tuple((key, _canonical_value(item)) for key, item in value.items())
        )
    raise TypeError("authority contains an unsupported invocation value")


def _value_projection(value: CanonicalInvocationValue) -> object:
    if type(value) is CanonicalNullValue:
        return {"kind": "NULL"}
    if type(value) is CanonicalBooleanValue:
        return {"kind": "BOOLEAN", "value": value.value}
    if type(value) is CanonicalIntegerValue:
        return {"kind": "INTEGER", "value": value.value}
    if type(value) is CanonicalUtf8StringValue:
        return {"kind": "UTF8_STRING", "value": value.value}
    if type(value) is CanonicalSequenceValue:
        return {
            "kind": "ORDERED_SEQUENCE",
            "items": [_value_projection(item) for item in value.items],
        }
    if type(value) is CanonicalMappingValue:
        return {
            "kind": "ORDERED_MAPPING",
            "entries": [
                {"key": key, "value": _value_projection(item)}
                for key, item in value.entries
            ],
        }
    raise TypeError("unsupported canonical invocation value")


def _binding_projection(value: ReconciliationInputBinding) -> object:
    projection = {"kind": type(value).__name__, "input_ordinal": value.input_ordinal}
    for name in (
        "source_binding_identity",
        "producer_node_id",
        "output_binding",
        "declared_type",
        "authority_identity",
        "binding_identity",
        "payload_projection_identity",
    ):
        if hasattr(value, name):
            projection[name] = getattr(value, name)
    if type(value) is TypedLiteralInputBinding:
        projection["value"] = _value_projection(value.value)
    return projection


def _plan_preimage(value: AttestedReconciliationExecutionPlan) -> object:
    return {
        "plan_version": value.plan_version,
        "registry_version": value.registry_version,
        "registry_attestation_identity": value.registry_attestation_identity,
        "primitive_inventory_identity": value.primitive_inventory_identity,
        "ledger_inventory_identity": value.ledger_inventory_identity,
        "composite_authorities": {
            name: getattr(value, name) for name in _EXPECTED
        }
        | {
            "canonical_parameter_authority_identity": (
                value.canonical_parameter_authority_identity
            )
        },
        "source_bindings": [
            {
                "reconciliation_id": item.reconciliation_id,
                "node_id": item.node_id,
                "input_ordinal": item.input_ordinal,
                "source_id": item.source_id,
                "source_contract_id": item.source_contract_id,
                "expected_state_kind": item.expected_state_kind,
                "required_members": list(item.required_members),
                "required_fields": list(item.required_fields),
                "availability_semantics": item.availability_semantics,
                "source_binding_identity": item.source_binding_identity,
            }
            for item in value.source_bindings
        ],
        "nodes": [
            {
                "reconciliation_id": node.reconciliation_id,
                "node_id": node.node_id,
                "primitive_id": node.primitive_id.value,
                "primitive_contract_version": node.primitive_contract_version,
                "ordered_inputs": [_binding_projection(item) for item in node.ordered_inputs],
                "canonical_parameters": _value_projection(node.canonical_parameters),
                "output_binding": node.output_binding,
                "output_type": node.output_type,
            }
            for node in value.nodes
        ],
        "terminal_bindings": [
            {
                "reconciliation_id": item.reconciliation_id,
                "producer_node_id": item.producer_node_id,
                "terminal_output_binding": item.terminal_output_binding,
                "observed_type": item.observed_type,
            }
            for item in value.terminal_bindings
        ],
    }


def _plan_identity(value: AttestedReconciliationExecutionPlan) -> str:
    return _hash_projection(_plan_preimage(value))


def _source_projection(record: dict[str, object]) -> dict[str, object]:
    return {
        "reconciliation_id": record["reconciliation_id"],
        "node_id": record["node_id"],
        "input_ordinal": record["input_ordinal"],
        "source_id": record["source_id"],
        "source_contract_id": record["source_contract_id"],
        "expected_state_kind": record["expected_state_kind"],
        "required_members": record["required_members"],
        "required_fields": record["required_fields"],
        "availability_semantics": record["availability_semantics"],
    }


def _render_projection(record: dict[str, object]) -> dict[str, object]:
    keys = (
        "reconciliation_id", "node_id", "input_ordinal", "declared_type",
        "template_id", "slot_id", "payload_key", "authority_reference",
        "value_projection", "null_policy", "ordering_rule",
    )
    return {key: record[key] for key in keys}


def _validate_render_authority(document: dict[str, object]) -> dict[tuple[str, str, int], dict[str, object]]:
    if tuple(document) != (
        "authority_kind", "schema_version", "authority_version",
        "parent_authorities", "binding_count", "bindings", "provenance",
    ):
        raise ValueError("render authority top-level inventory mismatch")
    if document["authority_kind"] != "MDE_RECONCILIATION_RENDER_PAYLOAD_INVOCATION_BINDINGS":
        raise ValueError("render authority kind mismatch")
    if document["schema_version"] != 1 or document["authority_version"] != 1:
        raise ValueError("render authority version mismatch")
    bindings = document["bindings"]
    if type(bindings) is not list or document["binding_count"] != 2 or len(bindings) != 2:
        raise ValueError("render authority binding inventory mismatch")
    expected = (
        ("RECON_038", "n04_render_markdown_template", 2, "methodology.run_id"),
        ("RECON_038", "n05_render_markdown_template", 2, "executive.family_table"),
    )
    result: dict[tuple[str, str, int], dict[str, object]] = {}
    for record, target in zip(bindings, expected, strict=True):
        if type(record) is not dict:
            raise ValueError("render binding must be an object")
        key = (record.get("reconciliation_id"), record.get("node_id"), record.get("input_ordinal"))
        if key != target[:3] or record.get("slot_id") != target[3] or record.get("payload_key") != target[3]:
            raise ValueError("render binding selector mismatch")
        if "runtime_payload" in record:
            raise ValueError("runtime payload values are prohibited")
        if record["value_projection"].get("normalization") != "PROHIBITED":
            raise ValueError("render normalization is prohibited")
        projection_identity = _hash_projection(_render_projection(record))
        if record.get("payload_projection_identity") != projection_identity:
            raise ValueError("render payload projection identity mismatch")
        binding = {name: item for name, item in record.items() if name != "binding_identity"}
        if record.get("binding_identity") != _hash_projection(binding):
            raise ValueError("render binding identity mismatch")
        result[key] = record
    first_selector = bindings[0]["authority_reference"]["selector_value"]
    if first_selector != {"artifact": "provenance.json", "json_pointer": "/run_id"}:
        raise ValueError("methodology selector mismatch")
    second = bindings[1]
    expected_fields = [
        "property_family", "member_count", "insufficient_evidence_count",
        "temporally_persistent_count", "temporally_unstable_count",
        "indeterminate_count",
    ]
    selector = second["authority_reference"]["selector_value"]
    if selector.get("projected_fields") != expected_fields:
        raise ValueError("executive projected fields mismatch")
    if selector.get("row_order") != {"field": "family_ordinal", "direction": "ASCENDING"}:
        raise ValueError("executive row order mismatch")
    if second["value_projection"].get("excluded_source_fields") != ["family_ordinal"]:
        raise ValueError("executive excluded field mismatch")
    return result


def build_attested_reconciliation_execution_plan(
    ledger_plan: AttestedLedgerPrimitivePlan,
    *,
    consumer_contract: AttestedRegistryConsumerContext,
    expanded_ledger_graph_artifact: bytes,
    ledger_primitive_bindings_artifact: bytes,
    source_authority_artifact: bytes,
    primitive_contract_authority_artifact: bytes,
    render_payload_authority_artifact: bytes,
    canonical_parameter_authority: CanonicalParameterAuthority,
) -> AttestedReconciliationExecutionPlan:
    """Build an immutable invocation plan without executing or acquiring data."""
    if type(ledger_plan) is not AttestedLedgerPrimitivePlan:
        raise TypeError("ledger_plan must be exact AttestedLedgerPrimitivePlan")
    if type(consumer_contract) is not AttestedRegistryConsumerContext:
        raise TypeError("consumer_contract must be exact AttestedRegistryConsumerContext")
    if type(canonical_parameter_authority) is not CanonicalParameterAuthority:
        raise TypeError(
            "canonical_parameter_authority must be exact CanonicalParameterAuthority"
        )
    validated_parameter_bindings: list[CanonicalParameterBinding] = []
    for binding in canonical_parameter_authority.bindings:
        validated_parameter_bindings.append(
            CanonicalParameterBinding(
                reconciliation_id=binding.reconciliation_id,
                node_id=binding.node_id,
                primitive_id=binding.primitive_id,
                parameter_name=binding.parameter_name,
                canonical_value=binding.canonical_value,
                declared_value_type=binding.declared_value_type,
                primitive_contract_authority_identity=(
                    binding.primitive_contract_authority_identity
                ),
                primitive_contract_version=binding.primitive_contract_version,
                source_ledger_authority_identity=(
                    binding.source_ledger_authority_identity
                ),
                authority_version=binding.authority_version,
                semantic_intent=binding.semantic_intent,
                decision_basis=binding.decision_basis,
                binding_identity=binding.binding_identity,
            )
        )
    validated_parameter_authority = CanonicalParameterAuthority(
        authority_kind=canonical_parameter_authority.authority_kind,
        schema_version=canonical_parameter_authority.schema_version,
        authority_version=canonical_parameter_authority.authority_version,
        source_ledger_authority_identity=(
            canonical_parameter_authority.source_ledger_authority_identity
        ),
        primitive_contract_authority_identity=(
            canonical_parameter_authority.primitive_contract_authority_identity
        ),
        bindings=tuple(validated_parameter_bindings),
        authority_identity=canonical_parameter_authority.authority_identity,
    )
    if validated_parameter_authority != _CANONICAL_PARAMETER_AUTHORITY:
        raise ValueError("canonical parameter authority does not match owner decision")
    parameter_authority_by_node = {
        (binding.reconciliation_id, binding.node_id, binding.primitive_id): {
            binding.parameter_name: binding.canonical_value
        }
        for binding in validated_parameter_authority.bindings
    }
    context = consume_attested_ledger_plan_for_reconciliation(
        ledger_plan, consumer_contract=consumer_contract
    )
    if context.ledger_inventory_identity != _EXPECTED_LEDGER_IDENTITY:
        raise ValueError("ledger provenance identity mismatch")

    graph = _document(expanded_ledger_graph_artifact, _EXPECTED["expanded_ledger_graph_identity"], "expanded ledger")
    overlay = _document(ledger_primitive_bindings_artifact, _EXPECTED["ledger_primitive_bindings_identity"], "ledger bindings")
    sources = _document(source_authority_artifact, _EXPECTED["source_authority_identity"], "source authority")
    contracts_document = _document(primitive_contract_authority_artifact, _EXPECTED["primitive_contract_authority_identity"], "primitive contracts")
    render_document = _document(render_payload_authority_artifact, _EXPECTED["render_payload_authority_identity"], "render authority")

    if overlay.get("authority_kind") != "MDE_A7_LEDGER_PRIMITIVE_BINDINGS" or overlay.get("binding_contract_version") != 1:
        raise ValueError("ledger binding authority mismatch")
    if contracts_document.get("authority_kind") != "MDE_A7_CLOSED_PRIMITIVE_CONTRACTS" or contracts_document.get("primitive_registry_version") != context.registry_version:
        raise ValueError("closed primitive authority mismatch")
    if overlay.get("source_expanded_graph_reference", {}).get("artifact_sha256") != _EXPECTED["expanded_ledger_graph_identity"][7:]:
        raise ValueError("ledger binding graph reference mismatch")
    if overlay.get("a1_contract_reference", {}).get("artifact_sha256") != _EXPECTED["source_authority_identity"][7:]:
        raise ValueError("ledger binding source reference mismatch")
    if contracts_document.get("ledger_binding_authority_reference", {}).get("identity") != _EXPECTED["ledger_primitive_bindings_identity"]:
        raise ValueError("primitive contract ledger reference mismatch")

    render_records = _validate_render_authority(render_document)
    source_contract_ids = {record["id"] for record in sources.get("contracts", [])}
    overlays = {
        (record["reconciliation_id"], record["node_id"]): record
        for record in overlay.get("node_bindings", [])
    }
    if len(overlays) != 100:
        raise ValueError("source overlay inventory mismatch")
    contract_by_id: dict[str, PrimitiveContract] = {
        contract.primitive_id.value: contract for contract in consumer_contract.contracts
    }

    source_bindings: list[ReconciliationSourceBinding] = []
    source_identity_by_node: dict[tuple[str, str], str] = {}
    for key, record in overlays.items():
        inputs = record.get("ordered_input_bindings")
        if type(inputs) is not list or len(inputs) != 1:
            raise ValueError("source overlay input inventory mismatch")
        binding = inputs[0]
        source_record = {
            "reconciliation_id": key[0],
            "node_id": key[1],
            "input_ordinal": binding["ordinal"],
            "source_id": binding["source_reference"],
            "source_contract_id": binding["required_source_contract_id"],
            "expected_state_kind": binding["expected_stronger_state_kind"],
            "required_members": binding["required_members"],
            "required_fields": binding["required_fields"],
            "availability_semantics": binding["availability_semantics"],
        }
        if source_record["source_contract_id"] not in source_contract_ids:
            raise ValueError("source contract reference is unresolved")
        source_identity = _hash_projection(_source_projection(source_record))
        source = ReconciliationSourceBinding(
            reconciliation_id=source_record["reconciliation_id"],
            node_id=source_record["node_id"],
            input_ordinal=source_record["input_ordinal"],
            source_id=source_record["source_id"],
            source_contract_id=source_record["source_contract_id"],
            expected_state_kind=source_record["expected_state_kind"],
            required_members=tuple(source_record["required_members"]),
            required_fields=tuple(source_record["required_fields"]),
            availability_semantics=source_record["availability_semantics"],
            source_binding_identity=source_identity,
        )
        source_bindings.append(source)
        source_identity_by_node[key] = source_identity

    nodes: list[ReconciliationExecutionNode] = []
    terminals: list[ReconciliationTerminalBinding] = []
    input_counts = {SourceInputBinding: 0, PriorOutputBinding: 0, TypedLiteralInputBinding: 0, AuthorityValueInputBinding: 0}
    items = graph.get("items")
    if type(items) is not list or len(items) != 65:
        raise ValueError("reconciliation inventory mismatch")
    for item in items:
        reconciliation_id = item["ledger_item_id"]
        raw_nodes = item["exact_primitive_nodes"]
        output_to_node: dict[str, str] = {}
        local_nodes: list[ReconciliationExecutionNode] = []
        for raw_node in raw_nodes:
            node_key = (reconciliation_id, raw_node["node_id"])
            primitive_id = PrimitiveId(raw_node["primitive_id"])
            contract = contract_by_id.get(primitive_id.value)
            if contract is None:
                raise ValueError("node primitive is not registry authorized")
            inputs: list[ReconciliationInputBinding] = []
            for ordinal, raw_input in enumerate(raw_node["ordered_inputs"], 1):
                if type(raw_input) is str and raw_input.startswith("source:"):
                    identity = source_identity_by_node.get(node_key)
                    if identity is None:
                        raise ValueError("source input lacks an A7 binding")
                    value: ReconciliationInputBinding = SourceInputBinding(ordinal, identity)
                elif type(raw_input) is str:
                    producer = output_to_node.get(raw_input)
                    if producer is None:
                        raise ValueError("prior output is unresolved or out of order")
                    value = PriorOutputBinding(ordinal, producer, raw_input)
                elif type(raw_input) is dict and "literal" in raw_input:
                    value = TypedLiteralInputBinding(ordinal, raw_input["type"], _canonical_value(raw_input["literal"]))
                elif type(raw_input) is dict and "literal_binding" in raw_input:
                    authority = render_records.get((reconciliation_id, raw_node["node_id"], ordinal))
                    if authority is None:
                        raise ValueError("authority-value input is unresolved")
                    value = AuthorityValueInputBinding(
                        ordinal,
                        authority["declared_type"],
                        _EXPECTED["render_payload_authority_identity"],
                        authority["binding_identity"],
                        authority["payload_projection_identity"],
                    )
                else:
                    raise ValueError("unsupported ledger input binding")
                inputs.append(value)
                input_counts[type(value)] += 1

            overlay_record = overlays.get(node_key)
            authority_parameters = parameter_authority_by_node.get(
                (reconciliation_id, raw_node["node_id"], primitive_id.value)
            )
            if authority_parameters is not None:
                parameters = authority_parameters
            elif overlay_record is not None:
                parameters = overlay_record["canonical_parameters"]
            else:
                parameters = raw_node["typed_parameters"]
            expected_parameter_names = tuple(value.name for value in contract.ordered_parameters)
            if tuple(parameters) != expected_parameter_names:
                raise ValueError("canonical parameter inventory differs from contract")
            canonical_parameters = _canonical_value(parameters)
            if type(canonical_parameters) is not CanonicalMappingValue:
                raise TypeError("canonical parameters must form a mapping")
            node = ReconciliationExecutionNode(
                reconciliation_id=reconciliation_id,
                node_id=raw_node["node_id"],
                primitive_id=primitive_id,
                primitive_contract_version=contract.contract_version,
                ordered_inputs=tuple(inputs),
                canonical_parameters=canonical_parameters,
                output_binding=raw_node["output_binding"],
                output_type=raw_node["output_type"],
            )
            if node.output_binding in output_to_node:
                raise ValueError("node output binding is not unique")
            output_to_node[node.output_binding] = node.node_id
            nodes.append(node)
            local_nodes.append(node)
        terminal_output = item["terminal_node"]
        producer = output_to_node.get(terminal_output)
        if producer is None:
            raise ValueError("terminal output does not resolve")
        terminals.append(ReconciliationTerminalBinding(reconciliation_id, producer, terminal_output, item["observed_type"]))

    if len(nodes) != 317 or sum(input_counts.values()) != 358 or len(source_bindings) != 100 or len(terminals) != 65:
        raise ValueError("execution-plan coverage mismatch")
    expected_partition = {SourceInputBinding: 100, PriorOutputBinding: 254, TypedLiteralInputBinding: 2, AuthorityValueInputBinding: 2}
    if input_counts != expected_partition:
        raise ValueError("execution input partition mismatch")
    if len({(node.reconciliation_id, node.node_id) for node in nodes}) != 317:
        raise ValueError("node identities are not unique")

    facts = dict(
        plan_version=1,
        registry_version=context.registry_version,
        registry_attestation_identity=context.registry_attestation_identity,
        primitive_inventory_identity=consumer_contract.primitive_inventory_identity,
        ledger_inventory_identity=context.ledger_inventory_identity,
        **_EXPECTED,
        source_bindings=tuple(source_bindings),
        nodes=tuple(nodes),
        terminal_bindings=tuple(terminals),
    )
    provisional = object.__new__(AttestedReconciliationExecutionPlan)
    for name, value in facts.items():
        object.__setattr__(provisional, name, value)
    object.__setattr__(provisional, "plan_identity", "sha256:" + "0" * 64)
    return AttestedReconciliationExecutionPlan(
        **facts,
        plan_identity=_plan_identity(provisional),
    )
