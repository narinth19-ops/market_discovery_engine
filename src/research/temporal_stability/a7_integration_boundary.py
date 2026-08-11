"""Immutable A7 provenance input for a future reconciliation consumer."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

from .attested_ledger_primitive_consumer import (
    AttestedLedgerPrimitivePlan,
    consume_attested_ledger_primitive_references,
)
from .attested_registry_consumer import (
    AttestedRegistryConsumerContext,
    consume_attested_registry_artifact,
)
from .primitive_contract_domain import PrimitiveContract
from .primitive_contract_registry import get_primitive_contract
from .registry_attested_artifact import RegistryAttestedArtifact


__all__ = (
    "AttestedReconciliationInputContext",
    "consume_attested_ledger_plan_for_reconciliation",
)


@dataclass(frozen=True)
class AttestedReconciliationInputContext:
    registry_version: int
    registry_attestation_identity: str
    ledger_inventory_identity: str
    reconciliation_ids: tuple[str, ...]
    node_ids: tuple[str, ...]
    primitive_ids: tuple[str, ...]
    contracts: tuple[PrimitiveContract, ...]


def _validate_consumer_contract(
    value: AttestedRegistryConsumerContext,
) -> AttestedRegistryConsumerContext:
    if type(value) is not AttestedRegistryConsumerContext:
        raise TypeError(
            "consumer_contract must be an AttestedRegistryConsumerContext"
        )
    artifact = RegistryAttestedArtifact(
        artifact_identity=value.artifact_identity,
        attestation_identity=value.attestation_identity,
        registry_version=value.registry_version,
        registry_authority_identity=value.registry_authority_identity,
        primitive_inventory_identity=value.primitive_inventory_identity,
        primitive_ids=value.primitive_ids,
        resolved_contracts=value.contracts,
    )
    canonical = consume_attested_registry_artifact(artifact)
    if canonical != value or any(
        observed is not expected
        for observed, expected in zip(
            value.contracts, canonical.contracts, strict=True
        )
    ):
        raise ValueError("consumer contract is not the canonical registry attestation")
    return canonical


def _ledger_identity(
    value: AttestedLedgerPrimitivePlan,
    primitive_inventory_identity: str,
) -> str:
    references = [
        {
            "reconciliation_id": reconciliation_id,
            "node_id": node_id,
            "primitive_id": primitive_id,
        }
        for reconciliation_id, node_id, primitive_id in zip(
            value.reconciliation_ids,
            value.node_ids,
            value.primitive_ids,
            strict=True,
        )
    ]
    encoded = json.dumps(
        {
            "primitive_inventory_identity": primitive_inventory_identity,
            "references": references,
        },
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def consume_attested_ledger_plan_for_reconciliation(
    ledger_plan: AttestedLedgerPrimitivePlan,
    *,
    consumer_contract: AttestedRegistryConsumerContext,
) -> AttestedReconciliationInputContext:
    """Validate and bind an A7 ledger plan without executing its primitives."""
    if type(ledger_plan) is not AttestedLedgerPrimitivePlan:
        raise TypeError("ledger_plan must be an AttestedLedgerPrimitivePlan")
    contract = _validate_consumer_contract(consumer_contract)

    if ledger_plan.registry_version != contract.registry_version:
        raise ValueError("ledger plan registry version mismatch")
    if (
        ledger_plan.registry_authority_identity
        != contract.registry_authority_identity
    ):
        raise ValueError("ledger plan registry authority identity mismatch")
    if (
        ledger_plan.primitive_inventory_identity
        != contract.primitive_inventory_identity
    ):
        raise ValueError("ledger plan primitive inventory identity mismatch")

    lengths = {
        len(ledger_plan.reconciliation_ids),
        len(ledger_plan.node_ids),
        len(ledger_plan.primitive_ids),
        len(ledger_plan.contracts),
    }
    if lengths != {317}:
        raise ValueError("ledger plan ordered inventory is incomplete")
    node_identities = tuple(
        zip(ledger_plan.reconciliation_ids, ledger_plan.node_ids, strict=True)
    )
    if len(set(node_identities)) != len(node_identities):
        raise ValueError("ledger plan contains duplicate node identities")

    contracts = tuple(
        get_primitive_contract(primitive_id)
        for primitive_id in ledger_plan.primitive_ids
    )
    if any(
        observed is not canonical
        for observed, canonical in zip(
            ledger_plan.contracts, contracts, strict=True
        )
    ):
        raise ValueError("ledger plan contains noncanonical primitive contracts")
    if not set(ledger_plan.primitive_ids).issubset(
        set(contract.primitive_ids)
    ):
        raise ValueError(
            "ledger plan primitive inventory is not a registry subset"
        )

    identity = _ledger_identity(
        ledger_plan, contract.primitive_inventory_identity
    )
    if identity != ledger_plan.ledger_inventory_identity:
        raise ValueError("ledger plan inventory identity mismatch")

    canonical_plan = consume_attested_ledger_primitive_references(
        tuple(
            zip(
                ledger_plan.reconciliation_ids,
                ledger_plan.node_ids,
                ledger_plan.primitive_ids,
                strict=True,
            )
        ),
        registry_context=contract,
    )
    if canonical_plan != ledger_plan or any(
        observed is not canonical
        for observed, canonical in zip(
            ledger_plan.contracts, canonical_plan.contracts, strict=True
        )
    ):
        raise ValueError("ledger plan is not anchored to canonical A7.3 provenance")

    return AttestedReconciliationInputContext(
        registry_version=contract.registry_version,
        registry_attestation_identity=contract.attestation_identity,
        ledger_inventory_identity=identity,
        reconciliation_ids=ledger_plan.reconciliation_ids,
        node_ids=ledger_plan.node_ids,
        primitive_ids=ledger_plan.primitive_ids,
        contracts=contracts,
    )
