"""Canonical binding for owner-approved A7 legacy parameter tokens."""

from __future__ import annotations

from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
)
from src.research.temporal_stability.primitive_execution_failure import (
    PrimitiveExecutionError,
)


__all__ = (
    "bind_duplicate_class_legacy_token",
    "bind_manifest_mode_legacy_token",
)


_DUPLICATE_CLASS_LEGACY_TOKENS = {
    "non_duplicate": "NON_DUPLICATE",
    "identical": "IDENTICAL",
    "conflicting": "CONFLICTING",
    "any": "ANY_DUPLICATE",
}

_MANIFEST_MODE_LEGACY_TOKENS = {
    "missing": "MISSING",
    "hash_or_bytes": "HASH_OR_BYTES",
    "unexpected": "UNEXPECTED",
}


def _require_exact_string(token: object) -> str:
    if type(token) is not str:
        raise TypeError("legacy token must be an exact string")
    return token


def _bind(
    token: object,
    mapping: dict[str, str],
) -> str:
    exact_token = _require_exact_string(token)

    try:
        return mapping[exact_token]
    except KeyError as error:
        raise PrimitiveExecutionError(
            "unknown legacy parameter token",
            failure_code=A7FailureCode.PARAMETER_SCHEMA_FAILURE,
        ) from error


def bind_duplicate_class_legacy_token(
    token: str,
) -> str:
    return _bind(
        token,
        _DUPLICATE_CLASS_LEGACY_TOKENS,
    )


def bind_manifest_mode_legacy_token(
    token: str,
) -> str:
    return _bind(
        token,
        _MANIFEST_MODE_LEGACY_TOKENS,
    )
