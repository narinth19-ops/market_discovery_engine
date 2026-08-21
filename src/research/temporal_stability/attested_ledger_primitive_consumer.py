"""Immutable provenance plan for the closed A7 ledger primitive inventory."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

from .attested_registry_consumer import (
    AttestedRegistryConsumerContext,
    consume_attested_registry_artifact,
)
from .primitive_contract_domain import PrimitiveContract
from .primitive_contract_registry import get_primitive_contract
from .registry_attested_artifact import RegistryAttestedArtifact


__all__ = (
    "AttestedLedgerPrimitivePlan",
    "consume_attested_ledger_primitive_references",
)


_EXPECTED_REFERENCE_COUNT = 317
_EXPECTED_PRIMITIVE_COUNT = 33
_EXPECTED_LEDGER_INVENTORY_IDENTITY = (
    "sha256:ca7868291fe7da0c54bd2c702245e94fedb09763fc3d0da21960a5b70da76b82"
)


@dataclass(frozen=True)
class AttestedLedgerPrimitivePlan:
    registry_version: int
    registry_authority_identity: str
    primitive_inventory_identity: str
    ledger_inventory_identity: str
    reconciliation_ids: tuple[str, ...]
    node_ids: tuple[str, ...]
    primitive_ids: tuple[str, ...]
    contracts: tuple[PrimitiveContract, ...]


def _validate_registry_context(
    context: AttestedRegistryConsumerContext,
) -> AttestedRegistryConsumerContext:
    if type(context) is not AttestedRegistryConsumerContext:
        raise TypeError(
            "registry_context must be an AttestedRegistryConsumerContext"
        )
    reconstructed = RegistryAttestedArtifact(
        artifact_identity=context.artifact_identity,
        attestation_identity=context.attestation_identity,
        registry_version=context.registry_version,
        registry_authority_identity=context.registry_authority_identity,
        primitive_inventory_identity=context.primitive_inventory_identity,
        primitive_ids=context.primitive_ids,
        resolved_contracts=context.contracts,
    )
    canonical = consume_attested_registry_artifact(reconstructed)
    if canonical != context:
        raise ValueError("registry context differs from canonical attestation")
    return canonical


def _validate_references(
    references: object,
) -> tuple[tuple[str, str, str], ...]:
    if type(references) is not tuple:
        raise TypeError("references must be an exact tuple")
    if len(references) != _EXPECTED_REFERENCE_COUNT:
        raise ValueError("ledger primitive reference inventory is incomplete or extra")
    if any(
        type(reference) is not tuple
        or len(reference) != 3
        or any(type(value) is not str or not value for value in reference)
        for reference in references
    ):
        raise TypeError("ledger primitive references must be immutable string triples")
    typed = references
    node_identities = tuple((value[0], value[1]) for value in typed)
    if len(set(node_identities)) != len(node_identities):
        raise ValueError("ledger primitive references contain duplicate node identities")
    return typed


def _ledger_inventory_identity(
    references: tuple[tuple[str, str, str], ...],
    primitive_inventory_identity: str,
) -> str:
    preimage = {
        "primitive_inventory_identity": primitive_inventory_identity,
        "references": [
            {
                "reconciliation_id": reconciliation_id,
                "node_id": node_id,
                "primitive_id": primitive_id,
            }
            for reconciliation_id, node_id, primitive_id in references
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


def consume_attested_ledger_primitive_references(
    references: tuple[tuple[str, str, str], ...],
    *,
    registry_context: AttestedRegistryConsumerContext,
) -> AttestedLedgerPrimitivePlan:
    """Bind the complete closed ledger inventory to canonical contracts."""
    context = _validate_registry_context(registry_context)
    typed_references = _validate_references(references)

    reconciliation_ids = tuple(value[0] for value in typed_references)
    node_ids = tuple(value[1] for value in typed_references)
    primitive_ids = tuple(value[2] for value in typed_references)
    contracts = tuple(get_primitive_contract(value) for value in primitive_ids)

    if len(set(primitive_ids)) != _EXPECTED_PRIMITIVE_COUNT:
        raise ValueError("ledger primitive inventory is not complete")
    if not set(primitive_ids).issubset(set(context.primitive_ids)):
        raise ValueError(
            "ledger primitives are not a subset of the attested "
            "registry inventory"
        )
    if any(
        contract is not get_primitive_contract(primitive_id)
        for primitive_id, contract in zip(primitive_ids, contracts, strict=True)
    ):
        raise ValueError("ledger primitive resolution is not canonical")

    identity = _ledger_inventory_identity(
        typed_references, context.primitive_inventory_identity
    )
    if identity != _EXPECTED_LEDGER_INVENTORY_IDENTITY:
        raise ValueError("ledger primitive reference identity mismatch")

    return AttestedLedgerPrimitivePlan(
        registry_version=context.registry_version,
        registry_authority_identity=context.registry_authority_identity,
        primitive_inventory_identity=context.primitive_inventory_identity,
        ledger_inventory_identity=identity,
        reconciliation_ids=reconciliation_ids,
        node_ids=node_ids,
        primitive_ids=primitive_ids,
        contracts=contracts,
    )
