"""Public deterministic identity boundary for ``SourceContract``."""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from enum import Enum
import hashlib
import json

from .source_contract_domain import SourceContract


__all__ = (
    "get_source_contract_identity",
)


def _project(value: object) -> object:
    if isinstance(value, Enum):
        return _project(value.value)

    if is_dataclass(value) and not isinstance(value, type):
        return tuple(
            (
                field.name,
                _project(getattr(value, field.name)),
            )
            for field in fields(value)
        )

    if type(value) is tuple:
        return tuple(
            _project(item)
            for item in value
        )

    if value is None or type(value) in {
        bool,
        int,
        float,
        str,
    }:
        return value

    raise TypeError(
        "SourceContract projection contains an unsupported value"
    )


def get_source_contract_identity(
    contract: SourceContract,
) -> str:
    """Return canonical identity of an exact ``SourceContract``."""

    if type(contract) is not SourceContract:
        raise TypeError(
            "contract must be an exact SourceContract"
        )

    projection = _project(contract)

    encoded = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return (
        "sha256:"
        + hashlib.sha256(encoded).hexdigest()
    )
