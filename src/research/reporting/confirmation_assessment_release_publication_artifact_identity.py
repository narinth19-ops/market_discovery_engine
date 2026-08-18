from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)

from src.research.reporting.confirmation_assessment_release_publication_artifact_bridge import (
    ConfirmationAssessmentReleasePublicationArtifactBridge,
)


CONFIRMATION_ASSESSMENT_RELEASE_PUBLICATION_ARTIFACT_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_assessment_release_publication_artifact_identity(
    *,
    artifact_bridge_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_release_publication_artifact_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_RELEASE_PUBLICATION_ARTIFACT_IDENTITY_CONTRACT_VERSION
            ),
            "artifact_bridge_identity": artifact_bridge_identity,
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactIdentity:
    artifact_bridge: ConfirmationAssessmentReleasePublicationArtifactBridge
    artifact_identity: str

    def __init__(
        self,
        *,
        artifact_bridge: ConfirmationAssessmentReleasePublicationArtifactBridge | None = None,
        artifact_bridge_identity: str | None = None,
    ) -> None:
        if artifact_bridge is not None:
            if not isinstance(
                artifact_bridge,
                ConfirmationAssessmentReleasePublicationArtifactBridge,
            ):
                raise TypeError(
                    "artifact_bridge must be ConfirmationAssessmentReleasePublicationArtifactBridge"
                )

            object.__setattr__(
                self,
                "artifact_bridge",
                artifact_bridge,
            )

            bridge_identity = compute_research_run_id(
                {
                    "release_chain_identity": (
                        artifact_bridge.finalization.finalization
                        .promotion.promotion.execution.execution.authority
                        .release_chain_identity
                    ),
                    "assessment_release_chain_identity": (
                        artifact_bridge.finalization.finalization
                        .promotion.promotion.execution.execution.authority
                        .assessment_release_chain_identity
                    ),
                }
            )

            object.__setattr__(
                self,
                "artifact_identity",
                compute_confirmation_assessment_release_publication_artifact_identity(
                    artifact_bridge_identity=bridge_identity,
                ),
            )
            return

        if artifact_bridge_identity is None:
            raise TypeError(
                "artifact_bridge or artifact_bridge_identity is required"
            )

        if not isinstance(
            artifact_bridge_identity,
            str,
        ):
            raise TypeError(
                "artifact_bridge_identity must be str"
            )

        object.__setattr__(
            self,
            "artifact_bridge",
            artifact_bridge_identity,
        )

        object.__setattr__(
            self,
            "artifact_identity",
            compute_confirmation_assessment_release_publication_artifact_identity(
                artifact_bridge_identity=artifact_bridge_identity,
            ),
        )
