from __future__ import annotations

from src.research.reporting.confirmation_release_package import (
    compute_confirmation_release_package_identity,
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


def verify_confirmation_release_package_identity(
    *,
    package_identity: str,
    release_identity: str,
    release_attestation_identity: str,
    publication_identity: str,
    result_identity: str,
) -> str:
    _require_sha256(
        package_identity,
        "package_identity",
    )

    _require_sha256(
        release_identity,
        "release_identity",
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
        compute_confirmation_release_package_identity(
            release_identity=release_identity,
            release_attestation_identity=(
                release_attestation_identity
            ),
            publication_identity=publication_identity,
            result_identity=result_identity,
        )
    )

    if package_identity != expected:
        raise ValueError(
            "confirmation release package identity mismatch"
        )

    return package_identity
