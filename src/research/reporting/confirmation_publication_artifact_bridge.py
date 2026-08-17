from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_PUBLICATION_ARTIFACT_BRIDGE_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_publication_artifact_bridge_identity(
    *,
    publication_chain_identity: str,
    publication_identity: str,
    release_identity: str,
    result_identity: str,
    artifact_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_publication_artifact_bridge_identity_contract_version": (
                CONFIRMATION_PUBLICATION_ARTIFACT_BRIDGE_IDENTITY_CONTRACT_VERSION
            ),
            "publication_chain_identity": (
                publication_chain_identity
            ),
            "publication_identity": (
                publication_identity
            ),
            "release_identity": (
                release_identity
            ),
            "result_identity": (
                result_identity
            ),
            "artifact_identity": (
                artifact_identity
            ),
        }
    )


@dataclass(frozen=True)
class ConfirmationPublicationArtifactBridge:
    bridge_identity: str
    publication_chain_identity: str
    publication_identity: str
    release_identity: str
    result_identity: str
    artifact_identity: str

    def __init__(
        self,
        *,
        publication_chain_identity: str,
        publication_identity: str,
        release_identity: str,
        result_identity: str,
        artifact_identity: str,
    ) -> None:
        object.__setattr__(
            self,
            "publication_chain_identity",
            publication_chain_identity,
        )

        object.__setattr__(
            self,
            "publication_identity",
            publication_identity,
        )

        object.__setattr__(
            self,
            "release_identity",
            release_identity,
        )

        object.__setattr__(
            self,
            "result_identity",
            result_identity,
        )

        object.__setattr__(
            self,
            "artifact_identity",
            artifact_identity,
        )

        object.__setattr__(
            self,
            "bridge_identity",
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
            ),
        )
