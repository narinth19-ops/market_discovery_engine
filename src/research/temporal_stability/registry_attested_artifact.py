"""Immutable attestation boundary for artifacts governed by A7 primitives."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .primitive_contract_domain import PrimitiveContract
from .primitive_registry_binding import (
    PrimitiveRegistryBinding,
    bind_primitive_registry,
)


__all__ = ("RegistryAttestedArtifact", "attest_registry_artifact")


_SHA256_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class RegistryAttestedArtifact:
    artifact_identity: str
    attestation_identity: str
    registry_version: int
    registry_authority_identity: str
    primitive_inventory_identity: str
    primitive_ids: tuple[str, ...]
    resolved_contracts: tuple[PrimitiveContract, ...]


def _attestation_identity(
    artifact_identity: str,
    binding: PrimitiveRegistryBinding,
) -> str:
    preimage = {
        "artifact_identity": artifact_identity,
        "registry_version": binding.registry_version,
        "registry_authority_identity": binding.registry_authority_identity,
        "primitive_inventory_identity": binding.primitive_inventory_identity,
        "primitive_ids": list(binding.primitive_ids),
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def attest_registry_artifact(
    artifact_identity: str,
    *,
    primitive_ids: tuple[str, ...],
    registry_binding: PrimitiveRegistryBinding,
) -> RegistryAttestedArtifact:
    """Attest an existing artifact identity against an exact registry binding."""
    if (
        type(artifact_identity) is not str
        or _SHA256_IDENTITY.fullmatch(artifact_identity) is None
    ):
        raise ValueError("artifact_identity must be a canonical SHA-256 identity")
    if type(primitive_ids) is not tuple:
        raise TypeError("primitive_ids must be an exact tuple")
    if type(registry_binding) is not PrimitiveRegistryBinding:
        raise TypeError("registry_binding must be a PrimitiveRegistryBinding")
    if primitive_ids != registry_binding.primitive_ids:
        raise ValueError("artifact primitive inventory differs from registry binding")

    canonical = bind_primitive_registry(
        primitive_ids,
        registry_version=registry_binding.registry_version,
        registry_authority_identity=registry_binding.registry_authority_identity,
        primitive_inventory_identity=registry_binding.primitive_inventory_identity,
    )
    if registry_binding != canonical:
        raise ValueError("registry binding metadata differs from canonical resolution")
    if any(
        observed is not expected
        for observed, expected in zip(
            registry_binding.contracts, canonical.contracts, strict=True
        )
    ):
        raise ValueError("registry binding does not own canonical contract objects")

    return RegistryAttestedArtifact(
        artifact_identity=artifact_identity,
        attestation_identity=_attestation_identity(artifact_identity, canonical),
        registry_version=canonical.registry_version,
        registry_authority_identity=canonical.registry_authority_identity,
        primitive_inventory_identity=canonical.primitive_inventory_identity,
        primitive_ids=canonical.primitive_ids,
        resolved_contracts=canonical.contracts,
    )
