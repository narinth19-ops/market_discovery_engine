from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_artifact_bridge import (
    ConfirmationAssessmentReleasePublicationArtifactBridge,
)


def build_confirmation_assessment_release_publication_artifact_bridge(
    *,
    bridge: ConfirmationAssessmentReleasePublicationArtifactBridge,
) -> ConfirmationAssessmentReleasePublicationArtifactBridge:
    if not isinstance(
        bridge,
        ConfirmationAssessmentReleasePublicationArtifactBridge,
    ):
        raise TypeError(
            "bridge must be ConfirmationAssessmentReleasePublicationArtifactBridge"
        )

    return bridge
