from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)
from src.research.reporting.confirmation_release_package_verifier import (
    verify_confirmation_release_package_identity,
)

from src.research.reporting.confirmation_publication_artifact_identity import (
    ConfirmationPublicationArtifactIdentity,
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
    release_package: ConfirmationReleasePackage
    bridge_identity: str
    publication_chain_identity: str
    publication_identity: str
    release_identity: str
    result_identity: str
    artifact_identity: str
    artifact_identity_carrier: ConfirmationPublicationArtifactIdentity

    def __init__(
        self,
        *,
        release_package: ConfirmationReleasePackage,
        publication_chain_identity: str,
        artifact_identity: ConfirmationPublicationArtifactIdentity,
    ) -> None:
        if not isinstance(
            release_package,
            ConfirmationReleasePackage,
        ):
            raise TypeError(
                "release_package must be ConfirmationReleasePackage"
            )

        if not isinstance(
            artifact_identity,
            ConfirmationPublicationArtifactIdentity,
        ):
            raise TypeError(
                "artifact_identity must be ConfirmationPublicationArtifactIdentity"
            )

        verify_confirmation_release_package_identity(
            package_identity=release_package.package_identity,
            release_execution_bridge_identity=(
                release_package.release_execution_bridge_identity
            ),
            release_identity=release_package.release_identity,
            release_attestation_identity=(
                release_package.release_attestation_identity
            ),
            publication_identity=release_package.publication_identity,
            result_identity=release_package.result_identity,
        )

        object.__setattr__(
            self,
            "release_package",
            release_package,
        )

        object.__setattr__(
            self,
            "publication_chain_identity",
            publication_chain_identity,
        )

        object.__setattr__(
            self,
            "publication_identity",
            release_package.publication_identity,
        )

        object.__setattr__(
            self,
            "release_identity",
            release_package.release_identity,
        )

        object.__setattr__(
            self,
            "result_identity",
            release_package.result_identity,
        )

        object.__setattr__(
            self,
            "artifact_identity_carrier",
            artifact_identity,
        )

        object.__setattr__(
            self,
            "artifact_identity",
            artifact_identity.artifact_identity,
        )

        object.__setattr__(
            self,
            "bridge_identity",
            compute_confirmation_publication_artifact_bridge_identity(
                publication_chain_identity=(
                    publication_chain_identity
                ),
                publication_identity=(
                    release_package.publication_identity
                ),
                release_identity=(
                    release_package.release_identity
                ),
                result_identity=(
                    release_package.result_identity
                ),
                artifact_identity=(
                    artifact_identity.artifact_identity
                ),
            ),
        )
