"""Public deterministic identity boundary for registry attestations."""

from __future__ import annotations

import hashlib
import json


__all__ = (
    "get_registry_attestation_identity",
)


def get_registry_attestation_identity(
    *,
    artifact_identity: str,
    registry_version: int,
    registry_authority_identity: str,
    primitive_inventory_identity: str,
    primitive_ids: tuple[str, ...],
) -> str:
    preimage = {
        "artifact_identity": artifact_identity,
        "registry_version": registry_version,
        "registry_authority_identity": registry_authority_identity,
        "primitive_inventory_identity": primitive_inventory_identity,
        "primitive_ids": list(primitive_ids),
    }

    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()
