from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_bridge import (
    compute_confirmation_assessment_release_bridge_identity,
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


def verify_confirmation_assessment_release_bridge_identity(
    *,
    bridge_identity: str,
    assessment_release_identity: str,
    release_attestation_identity: str,
    publication_identity: str,
    result_identity: str,
) -> str:
    _require_sha256(
        bridge_identity,
        "bridge_identity",
    )

    _require_sha256(
        assessment_release_identity,
        "assessment_release_identity",
    )

    _require_sha256(
        release_attestation_identity,
        "release_attestation_identity",
    )

    _require_sha256(
        publication_identity,
        "publication_identity",
    )

    _require_sha256(
        result_identity,
        "result_identity",
    )

    expected = (
        compute_confirmation_assessment_release_bridge_identity(
            assessment_release_identity=(
                assessment_release_identity
            ),
            release_attestation_identity=(
                release_attestation_identity
            ),
            publication_identity=publication_identity,
            result_identity=result_identity,
        )
    )

    if bridge_identity != expected:
        raise ValueError(
            "confirmation assessment release bridge identity mismatch"
        )

    return bridge_identity
