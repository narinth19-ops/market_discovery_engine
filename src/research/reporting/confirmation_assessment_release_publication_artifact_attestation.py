from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_artifact_identity import (
    ConfirmationAssessmentReleasePublicationArtifactIdentity,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactAttestation:
    artifact_identity: ConfirmationAssessmentReleasePublicationArtifactIdentity

    def __init__(
        self,
        *,
        artifact_identity: ConfirmationAssessmentReleasePublicationArtifactIdentity,
    ) -> None:
        if not isinstance(
            artifact_identity,
            ConfirmationAssessmentReleasePublicationArtifactIdentity,
        ):
            raise TypeError(
                "artifact_identity must be ConfirmationAssessmentReleasePublicationArtifactIdentity"
            )

        object.__setattr__(
            self,
            "artifact_identity",
            artifact_identity,
        )
