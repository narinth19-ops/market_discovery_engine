from __future__ import annotations

import hashlib
import json
from enum import Enum
from typing import Any

from .source_contract_registry import get_source_contracts, get_contract_version


__all__ = (
    "get_source_contract_registry_identity",
)


def _project(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, tuple):
        return [_project(item) for item in value]
    if isinstance(value, list):
        return [_project(item) for item in value]
    if isinstance(value, dict):
        return {
            str(key): _project(item)
            for key, item in sorted(value.items())
        }
    if hasattr(value, "__dataclass_fields__"):
        return {
            field: _project(getattr(value, field))
            for field in value.__dataclass_fields__
        }
    return value


def get_source_contract_registry_identity() -> str:
    projection = {
        "contract_version": get_contract_version(),
        "contracts": [
            _project(contract)
            for contract in get_source_contracts()
        ],
    }

    encoded = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()
