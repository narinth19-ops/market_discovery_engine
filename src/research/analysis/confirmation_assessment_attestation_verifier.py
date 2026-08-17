from __future__ import annotations

from src.research.analysis.confirmation_assessment_attestation import (
    compute_confirmation_assessment_attestation_identity,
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


def verify_confirmation_assessment_attestation_identity(
    *,
    attestation_identity: str,
    registry_identity: str,
    execution_identity: str,
) -> str:
    _require_sha256(
        attestation_identity,
        "attestation_identity",
    )
    _require_sha256(
        registry_identity,
        "registry_identity",
    )
    _require_sha256(
        execution_identity,
        "execution_identity",
    )

    expected = (
        compute_confirmation_assessment_attestation_identity(
            registry_identity=registry_identity,
            execution_identity=execution_identity,
        )
    )

    if attestation_identity != expected:
        raise ValueError(
            "confirmation assessment attestation identity mismatch"
        )

    return attestation_identity
