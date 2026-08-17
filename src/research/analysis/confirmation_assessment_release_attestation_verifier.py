from __future__ import annotations

from src.research.analysis.confirmation_assessment_release_attestation import (
    compute_confirmation_assessment_release_attestation_identity,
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


def verify_confirmation_assessment_release_attestation_identity(
    *,
    attestation_identity: str,
    release_identity: str,
    aggregate_attestation_identity: str,
) -> str:
    _require_sha256(
        attestation_identity,
        "attestation_identity",
    )
    _require_sha256(
        release_identity,
        "release_identity",
    )
    _require_sha256(
        aggregate_attestation_identity,
        "aggregate_attestation_identity",
    )

    expected = (
        compute_confirmation_assessment_release_attestation_identity(
            release_identity=release_identity,
            aggregate_attestation_identity=(
                aggregate_attestation_identity
            ),
        )
    )

    if attestation_identity != expected:
        raise ValueError(
            "confirmation assessment release attestation identity mismatch"
        )

    return attestation_identity
