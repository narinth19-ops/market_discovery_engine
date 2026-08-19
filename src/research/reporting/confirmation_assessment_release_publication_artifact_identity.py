from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)

from src.research.reporting.confirmation_assessment_release_publication_artifact_bridge import (
    ConfirmationAssessmentReleasePublicationArtifactBridge,
)


CONFIRMATION_ASSESSMENT_RELEASE_PUBLICATION_ARTIFACT_IDENTITY_CONTRACT_VERSION = 1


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

        _require_sha256(
            artifact_bridge_identity,
            "artifact_bridge_identity",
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
