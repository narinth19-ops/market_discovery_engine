from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_RELEASE_AUTHORITY_CONTRACT_VERSION = 1


def compute_confirmation_release_authority_identity(
    *,
    publication_chain_identity: str,
    release_chain_identity: str,
    publication_package_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_release_authority_contract_version": (
                CONFIRMATION_RELEASE_AUTHORITY_CONTRACT_VERSION
            ),
            "publication_chain_identity": (
                publication_chain_identity
            ),
            "release_chain_identity": (
                release_chain_identity
            ),
            "publication_package_identity": (
                publication_package_identity
            ),
        }
    )


@dataclass(frozen=True)
class ConfirmationReleaseAuthority:
    authority_identity: str
    publication_chain_identity: str
    release_chain_identity: str
    publication_package_identity: str

    def __init__(
        self,
        *,
        publication_chain_identity: str,
        release_chain_identity: str,
        publication_package_identity: str,
    ) -> None:

        object.__setattr__(
            self,
            "publication_chain_identity",
            publication_chain_identity,
        )

        object.__setattr__(
            self,
            "release_chain_identity",
            release_chain_identity,
        )

        object.__setattr__(
            self,
            "publication_package_identity",
            publication_package_identity,
        )

        object.__setattr__(
            self,
            "authority_identity",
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
            ),
        )
