from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_artifact_publication_verifier import (
    ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier,
)


def build_confirmation_assessment_release_publication_artifact_publication(
    *,
    publication: ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier,
) -> ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier:
    if not isinstance(
        publication,
        ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier,
    ):
        raise TypeError(
            "publication must be ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier"
        )

    return publication
