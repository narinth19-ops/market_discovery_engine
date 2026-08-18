from dataclasses import dataclass

from .confirmation_assessment_release_publication_artifact_release import (
    ConfirmationAssessmentReleasePublicationArtifactRelease,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublication:

    artifact_release: ConfirmationAssessmentReleasePublicationArtifactRelease

    def __post_init__(self) -> None:
        if not isinstance(
            self.artifact_release,
            ConfirmationAssessmentReleasePublicationArtifactRelease,
        ):
            raise TypeError(
                "artifact_release must be ConfirmationAssessmentReleasePublicationArtifactRelease"
            )

        object.__setattr__(
            self,
            "artifact_release",
            self.artifact_release,
        )
