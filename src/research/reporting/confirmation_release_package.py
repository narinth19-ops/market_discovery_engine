from __future__ import annotations

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_RELEASE_PACKAGE_IDENTITY_CONTRACT_VERSION = 1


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
