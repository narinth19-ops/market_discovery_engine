from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_PUBLICATION_AUTHORITY_CONTRACT_VERSION = 1


def compute_confirmation_publication_authority_identity(
    *,
    publication_package_identity: str,
    publication_chain_identity: str,
    artifact_attestation_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_publication_authority_contract_version": (
                CONFIRMATION_PUBLICATION_AUTHORITY_CONTRACT_VERSION
            ),
            "publication_package_identity": (
                publication_package_identity
            ),
            "publication_chain_identity": (
                publication_chain_identity
            ),
            "artifact_attestation_identity": (
                artifact_attestation_identity
            ),
        }
    )


@dataclass(frozen=True)
class ConfirmationPublicationAuthority:
    authority_identity: str
    publication_package_identity: str
    publication_chain_identity: str
    artifact_attestation_identity: str

    def __init__(
        self,
        *,
        publication_package_identity: str,
        publication_chain_identity: str,
        artifact_attestation_identity: str,
    ) -> None:
        object.__setattr__(
            self,
            "publication_package_identity",
            publication_package_identity,
        )

        object.__setattr__(
            self,
            "publication_chain_identity",
            publication_chain_identity,
        )

        object.__setattr__(
            self,
            "artifact_attestation_identity",
            artifact_attestation_identity,
        )

        object.__setattr__(
            self,
            "authority_identity",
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
            ),
        )
