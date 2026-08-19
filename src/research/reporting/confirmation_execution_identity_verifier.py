from __future__ import annotations

from src.research.reporting.confirmation_execution_identity import (
    compute_confirmation_execution_identity,
)


def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be sha256 identity"
        )

    digest = value.removeprefix("sha256:")

    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must be sha256:<64 lowercase hex>"
        )


def verify_confirmation_execution_identity(
    *,
    identity: str,
    candidate_manifest_identity: str,
    execution_contract_identity: str,
    identity_contract_version: int = 1,
) -> str:
    for field_name, value in (
        ("identity", identity),
        (
            "candidate_manifest_identity",
            candidate_manifest_identity,
        ),
        (
            "execution_contract_identity",
            execution_contract_identity,
        ),
    ):
        _require_sha256(
            value,
            field_name,
        )

    expected = (
        compute_confirmation_execution_identity(
            candidate_manifest_identity=(
                candidate_manifest_identity
            ),
            execution_contract_identity=(
                execution_contract_identity
            ),
            identity_contract_version=(
                identity_contract_version
            ),
        )
    )

    if identity != expected:
        raise ValueError(
            "confirmation execution identity mismatch"
        )

    return identity
