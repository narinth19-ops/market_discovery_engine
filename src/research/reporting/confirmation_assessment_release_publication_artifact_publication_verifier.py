from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_artifact_publication import (
    ConfirmationAssessmentReleasePublicationArtifactPublication,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier:
    publication: ConfirmationAssessmentReleasePublicationArtifactPublication

    def __init__(
        self,
        *,
        publication: ConfirmationAssessmentReleasePublicationArtifactPublication,
    ) -> None:
        if not isinstance(
            publication,
            ConfirmationAssessmentReleasePublicationArtifactPublication,
        ):
            raise TypeError(
                "publication must be ConfirmationAssessmentReleasePublicationArtifactPublication"
            )

        object.__setattr__(
            self,
            "publication",
            publication,
        )
