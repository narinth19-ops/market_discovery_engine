"""Public deterministic identity boundary for the A7 primitive inventory."""

from __future__ import annotations

import hashlib
import json

from .primitive_contract_domain import PrimitiveId
from .primitive_contract_registry import (
    get_primitive_contract_authority_identity,
    get_primitive_registry_version,
)


__all__ = (
    "get_primitive_inventory_identity",
)


def get_primitive_inventory_identity() -> str:
    preimage = {
        "primitive_registry_version": get_primitive_registry_version(),
        "registry_authority_identity": (
            get_primitive_contract_authority_identity()
        ),
        "primitive_order": [
            primitive_id.value
            for primitive_id in PrimitiveId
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
