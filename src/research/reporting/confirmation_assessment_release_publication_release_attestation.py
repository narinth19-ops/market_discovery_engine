from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_identity import (
    ConfirmationAssessmentReleasePublicationReleaseIdentity,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleaseAttestation:
    release_identity: ConfirmationAssessmentReleasePublicationReleaseIdentity

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_identity,
            ConfirmationAssessmentReleasePublicationReleaseIdentity,
        ):
            raise TypeError(
                "release_identity must be ConfirmationAssessmentReleasePublicationReleaseIdentity"
            )

        object.__setattr__(
            self,
            "release_identity",
            self.release_identity,
        )
