"""Fail-closed consumer context for registry-attested primitive references."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

from .primitive_contract_domain import PrimitiveContract
from .primitive_contract_registry import (
    get_primitive_contract,
    get_primitive_contract_authority_identity,
    get_primitive_registry_version,
)
from .primitive_registry_binding import bind_primitive_registry
from .registry_attestation_identity import (
    get_registry_attestation_identity,
)
from .registry_attested_artifact import RegistryAttestedArtifact


__all__ = (
    "AttestedRegistryConsumerContext",
    "consume_attested_registry_artifact",
)


@dataclass(frozen=True)
class AttestedRegistryConsumerContext:
    artifact_identity: str
    attestation_identity: str
    registry_version: int
    registry_authority_identity: str
    primitive_inventory_identity: str
    primitive_ids: tuple[str, ...]
    contracts: tuple[PrimitiveContract, ...]


def consume_attested_registry_artifact(
    attested_artifact: RegistryAttestedArtifact,
) -> AttestedRegistryConsumerContext:
    """Validate an attestation and expose only canonical registry contracts."""
    if type(attested_artifact) is not RegistryAttestedArtifact:
        raise TypeError("attested_artifact must be a RegistryAttestedArtifact")

    if attested_artifact.registry_version != get_primitive_registry_version():
        raise ValueError("attested artifact registry version is stale")
    if (
        attested_artifact.registry_authority_identity
        != get_primitive_contract_authority_identity()
    ):
        raise ValueError("attested artifact registry authority identity mismatch")

    primitive_ids = attested_artifact.primitive_ids
    canonical_binding = bind_primitive_registry(
        primitive_ids,
        registry_version=attested_artifact.registry_version,
        registry_authority_identity=attested_artifact.registry_authority_identity,
        primitive_inventory_identity=attested_artifact.primitive_inventory_identity,
    )
    if (
        canonical_binding.primitive_inventory_identity
        != attested_artifact.primitive_inventory_identity
    ):
        raise ValueError("attested artifact primitive inventory identity mismatch")

    contracts = tuple(get_primitive_contract(value) for value in primitive_ids)
    if len(attested_artifact.resolved_contracts) != len(contracts) or any(
        observed is not canonical
        for observed, canonical in zip(
            attested_artifact.resolved_contracts, contracts, strict=True
        )
    ):
        raise ValueError("attested artifact does not contain canonical contracts")
    if attested_artifact.attestation_identity != (
        get_registry_attestation_identity(
            artifact_identity=attested_artifact.artifact_identity,
            registry_version=attested_artifact.registry_version,
            registry_authority_identity=(
                attested_artifact.registry_authority_identity
            ),
            primitive_inventory_identity=(
                attested_artifact.primitive_inventory_identity
            ),
            primitive_ids=attested_artifact.primitive_ids,
        )
    ):
        raise ValueError("artifact attestation identity mismatch")

    return AttestedRegistryConsumerContext(
        artifact_identity=attested_artifact.artifact_identity,
        attestation_identity=attested_artifact.attestation_identity,
        registry_version=attested_artifact.registry_version,
        registry_authority_identity=attested_artifact.registry_authority_identity,
        primitive_inventory_identity=attested_artifact.primitive_inventory_identity,
        primitive_ids=primitive_ids,
        contracts=contracts,
    )
