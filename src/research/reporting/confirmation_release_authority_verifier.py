from __future__ import annotations

from src.research.reporting.confirmation_release_authority import (
    compute_confirmation_release_authority_identity,
)


def verify_confirmation_release_authority_identity(
    *,
    authority_identity: str,
    publication_chain_identity: str,
    release_chain_identity: str,
    publication_package_identity: str,
) -> str:
    expected = (
        compute_confirmation_release_authority_identity(
            publication_chain_identity=(
                publication_chain_identity
            ),
            release_chain_identity=(
                release_chain_identity
            ),
            publication_package_identity=(
                publication_package_identity
            ),
        )
    )

    if authority_identity != expected:
        raise ValueError(
            "confirmation release authority identity mismatch"
        )

    return authority_identity
