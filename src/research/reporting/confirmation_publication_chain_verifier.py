from __future__ import annotations

from src.research.reporting.confirmation_publication_chain import (
    compute_confirmation_publication_chain_identity,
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


def verify_confirmation_publication_chain_identity(
    *,
    chain_identity: str,
    publication_bridge_identity: str,
    release_package_identity: str,
    release_chain_identity: str,
    release_identity: str,
    publication_identity: str,
    result_identity: str,
) -> str:
    for field_name, value in (
        (
            "chain_identity",
            chain_identity,
        ),
        (
            "publication_bridge_identity",
            publication_bridge_identity,
        ),
        (
            "release_package_identity",
            release_package_identity,
        ),
        (
            "release_chain_identity",
            release_chain_identity,
        ),
        (
            "release_identity",
            release_identity,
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

    expected = (
        compute_confirmation_publication_chain_identity(
            publication_bridge_identity=(
                publication_bridge_identity
            ),
            release_package_identity=(
                release_package_identity
            ),
            release_chain_identity=(
                release_chain_identity
            ),
            release_identity=(
                release_identity
            ),
            publication_identity=(
                publication_identity
            ),
            result_identity=(
                result_identity
            ),
        )
    )

    if chain_identity != expected:
        raise ValueError(
            "confirmation publication chain identity mismatch"
        )

    return chain_identity
