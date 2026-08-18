from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release import (
    ConfirmationAssessmentReleasePublicationRelease,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleaseIdentity:
    release: ConfirmationAssessmentReleasePublicationRelease

    def __post_init__(self) -> None:
        if not isinstance(
            self.release,
            ConfirmationAssessmentReleasePublicationRelease,
        ):
            raise TypeError(
                "release must be ConfirmationAssessmentReleasePublicationRelease"
            )

        object.__setattr__(
            self,
            "release",
            self.release,
        )
