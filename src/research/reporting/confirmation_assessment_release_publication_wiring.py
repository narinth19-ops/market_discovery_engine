from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication import (
    ConfirmationAssessmentReleasePublication,
)

from src.research.reporting.confirmation_assessment_release_publication_artifact_release import (
    ConfirmationAssessmentReleasePublicationArtifactRelease,
)


def build_confirmation_assessment_release_publication(
    *,
    artifact_release: ConfirmationAssessmentReleasePublicationArtifactRelease,
) -> ConfirmationAssessmentReleasePublication:
    return ConfirmationAssessmentReleasePublication(
        artifact_release=artifact_release,
    )
