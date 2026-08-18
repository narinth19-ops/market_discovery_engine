from __future__ import annotations

from src.research.reporting.confirmation_publication_authority import (
    compute_confirmation_publication_authority_identity,
)


def verify_confirmation_publication_authority_identity(
    *,
    authority_identity: str,
    publication_package_identity: str,
    publication_chain_identity: str,
    artifact_attestation_identity: str,
) -> str:
    expected = (
        compute_confirmation_publication_authority_identity(
            publication_package_identity=(
                publication_package_identity
            ),
            publication_chain_identity=(
                publication_chain_identity
            ),
            artifact_attestation_identity=(
                artifact_attestation_identity
            ),
        )
    )

    if authority_identity != expected:
        raise ValueError(
            "confirmation publication authority identity mismatch"
        )

    return authority_identity
