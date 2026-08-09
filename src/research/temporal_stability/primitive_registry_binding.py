"""Fail-closed metadata binding for consumers of the A7 primitive registry."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

from .primitive_contract_domain import (
    PrimitiveContract,
    PrimitiveInputContract,
    PrimitiveOutputContract,
    PrimitiveParameterContract,
    PrimitiveId,
)
from .primitive_contract_registry import (
    get_primitive_contract,
    get_primitive_contract_authority_identity,
    get_primitive_registry_version,
)


__all__ = ("PrimitiveRegistryBinding", "bind_primitive_registry")


@dataclass(frozen=True)
class PrimitiveRegistryBinding:
    registry_version: int
    registry_authority_identity: str
    primitive_inventory_identity: str
    primitive_ids: tuple[str, ...]
    contracts: tuple[PrimitiveContract, ...]
    parameters: tuple[tuple[PrimitiveParameterContract, ...], ...]
    input_contracts: tuple[tuple[PrimitiveInputContract, ...], ...]
    output_contracts: tuple[PrimitiveOutputContract, ...]


def _canonical_inventory() -> tuple[str, ...]:
    return tuple(
        get_primitive_contract(primitive_id).primitive_id.value
        for primitive_id in PrimitiveId
    )


def _inventory_identity() -> str:
    preimage = {
        "primitive_registry_version": get_primitive_registry_version(),
        "registry_authority_identity": (
            get_primitive_contract_authority_identity()
        ),
        "primitive_order": list(_canonical_inventory()),
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def bind_primitive_registry(
    primitive_ids: tuple[str, ...],
    *,
    registry_version: int,
    registry_authority_identity: str,
    primitive_inventory_identity: str,
) -> PrimitiveRegistryBinding:
    """Resolve a deterministic primitive subset against exact registry identity."""
    if type(primitive_ids) is not tuple:
        raise TypeError("primitive_ids must be an exact tuple")
    if not primitive_ids:
        raise ValueError("primitive_ids must be nonempty")
    if any(type(value) is not str for value in primitive_ids):
        raise TypeError("primitive identifiers must be exact strings")
    if len(set(primitive_ids)) != len(primitive_ids):
        raise ValueError("primitive identifiers contain duplicates")

    expected_version = get_primitive_registry_version()
    if type(registry_version) is not int or registry_version != expected_version:
        raise ValueError("primitive registry version mismatch")

    expected_authority = get_primitive_contract_authority_identity()
    if (
        type(registry_authority_identity) is not str
        or registry_authority_identity != expected_authority
    ):
        raise ValueError("primitive registry authority identity mismatch")

    expected_inventory_identity = _inventory_identity()
    if (
        type(primitive_inventory_identity) is not str
        or primitive_inventory_identity != expected_inventory_identity
    ):
        raise ValueError("primitive inventory identity mismatch")

    inventory = _canonical_inventory()
    if len(primitive_ids) == len(inventory) and primitive_ids != inventory:
        raise ValueError("complete primitive inventory is not in canonical order")

    contracts = tuple(get_primitive_contract(value) for value in primitive_ids)
    return PrimitiveRegistryBinding(
        registry_version=expected_version,
        registry_authority_identity=expected_authority,
        primitive_inventory_identity=expected_inventory_identity,
        primitive_ids=primitive_ids,
        contracts=contracts,
        parameters=tuple(value.ordered_parameters for value in contracts),
        input_contracts=tuple(value.ordered_input_contracts for value in contracts),
        output_contracts=tuple(value.output_contract for value in contracts),
    )
