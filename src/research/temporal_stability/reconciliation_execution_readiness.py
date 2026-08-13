"""Deterministic pre-execution coverage for an attested reconciliation plan."""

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
from .primitive_contract_domain import PrimitiveId
from .primitive_runtime_dispatch import (
    RuntimeDispatchRegistry,
    build_runtime_dispatch_registry,
)


__all__ = (
    "ReconciliationExecutionReadiness",
    "assess_reconciliation_execution_readiness",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_CANONICAL_ORDER = {value: ordinal for ordinal, value in enumerate(PrimitiveId)}


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _readiness_identity(
    *,
    registry_version: int,
    registry_attestation_identity: str,
    ledger_inventory_identity: str,
    dispatch_version: int,
    implementation_inventory_identity: str,
    ordered_node_count: int,
    required_primitive_ids: tuple[PrimitiveId, ...],
    implemented_primitive_ids: tuple[PrimitiveId, ...],
    missing_primitive_ids: tuple[PrimitiveId, ...],
    unavailable_node_identities: tuple[tuple[str, str, PrimitiveId], ...],
    ready: bool,
) -> str:
    preimage = {
        "registry_version": registry_version,
        "registry_attestation_identity": registry_attestation_identity,
        "ledger_inventory_identity": ledger_inventory_identity,
        "dispatch_version": dispatch_version,
        "implementation_inventory_identity": implementation_inventory_identity,
        "ordered_node_count": ordered_node_count,
        "required_primitive_ids": [value.value for value in required_primitive_ids],
        "implemented_primitive_ids": [
            value.value for value in implemented_primitive_ids
        ],
        "missing_primitive_ids": [value.value for value in missing_primitive_ids],
        "unavailable_node_identities": [
            {
                "reconciliation_id": reconciliation_id,
                "node_id": node_id,
                "primitive_id": primitive_id.value,
            }
            for reconciliation_id, node_id, primitive_id in unavailable_node_identities
        ],
        "ready": ready,
    }
    return "sha256:" + hashlib.sha256(_canonical_bytes(preimage)).hexdigest()


def _validate_primitive_inventory(
    name: str,
    values: tuple[PrimitiveId, ...],
) -> None:
    if type(values) is not tuple:
        raise TypeError(f"{name} must be an exact tuple")
    if any(type(value) is not PrimitiveId for value in values):
        raise TypeError(f"{name} must contain exact PrimitiveId values")
    if len(set(values)) != len(values):
        raise ValueError(f"{name} contains duplicate primitive identifiers")
    if values != tuple(sorted(values, key=_CANONICAL_ORDER.__getitem__)):
        raise ValueError(f"{name} is not in canonical PrimitiveId order")


@dataclass(frozen=True)
class ReconciliationExecutionReadiness:
    registry_version: int
    registry_attestation_identity: str
    ledger_inventory_identity: str
    dispatch_version: int
    implementation_inventory_identity: str
    ordered_node_count: int
    required_primitive_ids: tuple[PrimitiveId, ...]
    implemented_primitive_ids: tuple[PrimitiveId, ...]
    missing_primitive_ids: tuple[PrimitiveId, ...]
    unavailable_node_identities: tuple[tuple[str, str, PrimitiveId], ...]
    ready: bool
    readiness_identity: str

    def __post_init__(self) -> None:
        for name in ("registry_version", "dispatch_version"):
            value = getattr(self, name)
            if type(value) is not int:
                raise TypeError(f"{name} must be an exact int")
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        if type(self.ordered_node_count) is not int:
            raise TypeError("ordered_node_count must be an exact int")
        if self.ordered_node_count < 0:
            raise ValueError("ordered_node_count must be nonnegative")
        for name in (
            "registry_attestation_identity",
            "ledger_inventory_identity",
            "implementation_inventory_identity",
            "readiness_identity",
        ):
            value = getattr(self, name)
            if type(value) is not str or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{name} must be a prefixed SHA-256 identity")

        _validate_primitive_inventory(
            "required_primitive_ids", self.required_primitive_ids
        )
        _validate_primitive_inventory(
            "implemented_primitive_ids", self.implemented_primitive_ids
        )
        _validate_primitive_inventory(
            "missing_primitive_ids", self.missing_primitive_ids
        )
        required = set(self.required_primitive_ids)
        implemented = set(self.implemented_primitive_ids)
        missing = set(self.missing_primitive_ids)
        if implemented & missing or implemented | missing != required:
            raise ValueError("implemented and missing inventories do not partition required")

        if type(self.unavailable_node_identities) is not tuple:
            raise TypeError("unavailable_node_identities must be an exact tuple")
        node_identities: list[tuple[str, str]] = []
        for record in self.unavailable_node_identities:
            if type(record) is not tuple or len(record) != 3:
                raise TypeError("unavailable nodes must be exact immutable triples")
            reconciliation_id, node_id, primitive_id = record
            if (
                type(reconciliation_id) is not str
                or not reconciliation_id
                or type(node_id) is not str
                or not node_id
                or type(primitive_id) is not PrimitiveId
            ):
                raise TypeError("unavailable node triple has invalid field types")
            if primitive_id not in missing:
                raise ValueError("unavailable node primitive is not missing")
            node_identities.append((reconciliation_id, node_id))
        if len(set(node_identities)) != len(node_identities):
            raise ValueError("unavailable node identities contain duplicates")
        if len(self.unavailable_node_identities) > self.ordered_node_count:
            raise ValueError("unavailable node count exceeds ordered node count")
        if type(self.ready) is not bool:
            raise TypeError("ready must be an exact bool")
        expected_ready = not self.missing_primitive_ids
        if self.ready is not expected_ready:
            raise ValueError("ready state differs from missing inventory")
        if self.ready is (bool(self.unavailable_node_identities)):
            raise ValueError("ready state differs from unavailable nodes")

        expected_identity = _readiness_identity(
            registry_version=self.registry_version,
            registry_attestation_identity=self.registry_attestation_identity,
            ledger_inventory_identity=self.ledger_inventory_identity,
            dispatch_version=self.dispatch_version,
            implementation_inventory_identity=(
                self.implementation_inventory_identity
            ),
            ordered_node_count=self.ordered_node_count,
            required_primitive_ids=self.required_primitive_ids,
            implemented_primitive_ids=self.implemented_primitive_ids,
            missing_primitive_ids=self.missing_primitive_ids,
            unavailable_node_identities=self.unavailable_node_identities,
            ready=self.ready,
        )
        if self.readiness_identity != expected_identity:
            raise ValueError("readiness identity mismatch")


def assess_reconciliation_execution_readiness(
    ledger_plan: AttestedLedgerPrimitivePlan,
    *,
    consumer_contract: AttestedRegistryConsumerContext,
    dispatch: RuntimeDispatchRegistry,
) -> ReconciliationExecutionReadiness:
    if type(ledger_plan) is not AttestedLedgerPrimitivePlan:
        raise TypeError("ledger_plan must be an exact AttestedLedgerPrimitivePlan")
    if type(consumer_contract) is not AttestedRegistryConsumerContext:
        raise TypeError(
            "consumer_contract must be an exact AttestedRegistryConsumerContext"
        )
    if type(dispatch) is not RuntimeDispatchRegistry:
        raise TypeError("dispatch must be an exact RuntimeDispatchRegistry")

    context = consume_attested_ledger_plan_for_reconciliation(
        ledger_plan,
        consumer_contract=consumer_contract,
    )
    canonical_dispatch = build_runtime_dispatch_registry(
        dispatch.implementations,
        dispatch_version=dispatch.dispatch_version,
        primitive_registry_version=dispatch.primitive_registry_version,
        primitive_registry_authority_identity=(
            dispatch.primitive_registry_authority_identity
        ),
        primitive_inventory_identity=dispatch.primitive_inventory_identity,
    )
    if dispatch != canonical_dispatch:
        raise ValueError("dispatch differs from canonical runtime authority")
    if context.registry_version != dispatch.primitive_registry_version:
        raise ValueError("reconciliation and dispatch registry versions differ")

    node_primitives = tuple(PrimitiveId(value) for value in context.primitive_ids)
    if len(context.contracts) != len(node_primitives) or any(
        contract.primitive_id is not primitive_id
        for contract, primitive_id in zip(
            context.contracts,
            node_primitives,
            strict=True,
        )
    ):
        raise ValueError("reconciliation contracts differ from primitive references")

    required_set = set(node_primitives)
    implemented_set = {
        implementation.primitive_id
        for implementation in canonical_dispatch.implementations
    } & required_set
    missing_set = required_set - implemented_set
    required = tuple(value for value in PrimitiveId if value in required_set)
    implemented = tuple(value for value in PrimitiveId if value in implemented_set)
    missing = tuple(value for value in PrimitiveId if value in missing_set)
    unavailable = tuple(
        (reconciliation_id, node_id, primitive_id)
        for reconciliation_id, node_id, primitive_id in zip(
            context.reconciliation_ids,
            context.node_ids,
            node_primitives,
            strict=True,
        )
        if primitive_id in missing_set
    )
    facts = {
        "registry_version": context.registry_version,
        "registry_attestation_identity": context.registry_attestation_identity,
        "ledger_inventory_identity": context.ledger_inventory_identity,
        "dispatch_version": canonical_dispatch.dispatch_version,
        "implementation_inventory_identity": (
            canonical_dispatch.implementation_inventory_identity
        ),
        "ordered_node_count": len(node_primitives),
        "required_primitive_ids": required,
        "implemented_primitive_ids": implemented,
        "missing_primitive_ids": missing,
        "unavailable_node_identities": unavailable,
        "ready": not missing,
    }
    return ReconciliationExecutionReadiness(
        **facts,
        readiness_identity=_readiness_identity(**facts),
    )
