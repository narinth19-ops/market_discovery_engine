from dataclasses import dataclass

from .confirmation_assessment_release_publication_artifact_publication_finalization import (
    ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactRelease:
    finalization: ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization

    def __post_init__(self) -> None:
        if not isinstance(
            self.finalization,
            ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization,
        ):
            raise TypeError(
                "finalization must be ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization"
            )

        object.__setattr__(
            self,
            "finalization",
            self.finalization,
        )
