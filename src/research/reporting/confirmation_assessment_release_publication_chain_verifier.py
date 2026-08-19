from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_chain import (
    compute_confirmation_assessment_release_publication_chain_identity,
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


def verify_confirmation_assessment_release_publication_chain_identity(
    *,
    assessment_release_chain_identity: str,
    publication_identity: str,
    release_attestation_identity: str,
    result_identity: str,
    chain_identity: str,
) -> str:
    for field_name, value in (
        (
            "assessment_release_chain_identity",
            assessment_release_chain_identity,
        ),
        (
            "publication_identity",
            publication_identity,
        ),
        (
            "release_attestation_identity",
            release_attestation_identity,
        ),
        (
            "result_identity",
            result_identity,
        ),
        (
            "chain_identity",
            chain_identity,
        ),
    ):
        _require_sha256(
            value,
            field_name,
        )

    expected = (
        compute_confirmation_assessment_release_publication_chain_identity(
            assessment_release_chain_identity=(
                assessment_release_chain_identity
            ),
            publication_identity=publication_identity,
            release_attestation_identity=(
                release_attestation_identity
            ),
            result_identity=result_identity,
        )
    )

    if chain_identity != expected:
        raise ValueError(
            "confirmation assessment release publication chain identity does not match computed identity"
        )

    return chain_identity
