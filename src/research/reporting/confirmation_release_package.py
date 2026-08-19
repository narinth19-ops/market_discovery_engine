from __future__ import annotations

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_RELEASE_PACKAGE_IDENTITY_CONTRACT_VERSION = 1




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


def compute_confirmation_release_package_identity(
    *,
    release_identity: str,
    release_attestation_identity: str,
    publication_identity: str,
    result_identity: str,
    identity_contract_version: int = (
        CONFIRMATION_RELEASE_PACKAGE_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    for field_name, value in (
        (
            "release_identity",
            release_identity,
        ),
        (
            "release_attestation_identity",
            release_attestation_identity,
        ),
        (
            "publication_identity",
            publication_identity,
        ),
        (
            "result_identity",
            result_identity,
        ),
    ):
        _require_sha256(
            value,
            field_name,
        )

    return compute_research_run_id(
        {
            "identity_contract_version": (
                identity_contract_version
            ),
            "release_identity": (
                release_identity
            ),
            "release_attestation_identity": (
                release_attestation_identity
            ),
            "publication_identity": (
                publication_identity
            ),
            "result_identity": (
                result_identity
            ),
        }
    )
