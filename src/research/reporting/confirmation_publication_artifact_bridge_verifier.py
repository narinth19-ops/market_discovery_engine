from __future__ import annotations

from src.research.reporting.confirmation_publication_artifact_bridge import (
    compute_confirmation_publication_artifact_bridge_identity,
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


def verify_confirmation_publication_artifact_bridge_identity(
    *,
    bridge_identity: str,
    publication_chain_identity: str,
    publication_identity: str,
    release_identity: str,
    result_identity: str,
    artifact_identity: str,
) -> str:
    for field_name, value in (
        (
            "bridge_identity",
            bridge_identity,
        ),
        (
            "publication_chain_identity",
            publication_chain_identity,
        ),
        (
            "publication_identity",
            publication_identity,
        ),
        (
            "release_identity",
            release_identity,
        ),
        (
            "result_identity",
            result_identity,
        ),
        (
            "artifact_identity",
            artifact_identity,
        ),
    ):
        _require_sha256(
            value,
            field_name,
        )

    expected = (
        compute_confirmation_publication_artifact_bridge_identity(
            publication_chain_identity=(
                publication_chain_identity
            ),
            publication_identity=(
                publication_identity
            ),
            release_identity=(
                release_identity
            ),
            result_identity=(
                result_identity
            ),
            artifact_identity=(
                artifact_identity
            ),
        )
    )

    if bridge_identity != expected:
        raise ValueError(
            "confirmation publication artifact bridge identity mismatch"
        )

    return bridge_identity
