from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_chain import (
    compute_confirmation_assessment_release_publication_chain_identity,
)


def verify_confirmation_assessment_release_publication_chain_identity(
    *,
    assessment_release_chain_identity: str,
    publication_identity: str,
    release_attestation_identity: str,
    result_identity: str,
    chain_identity: str,
) -> str:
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
