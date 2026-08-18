from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity import (
    ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation:
    publication_identity: ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity

    def __post_init__(self) -> None:
        if not isinstance(
            self.publication_identity,
            ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity,
        ):
            raise TypeError(
                "publication_identity must be ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity"
            )

        object.__setattr__(
            self,
            "publication_identity",
            self.publication_identity,
        )
