from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_release_package_identity import (
    ConfirmationAssessmentReleasePublicationReleasePackageIdentity,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageAttestation:
    release_package_identity: ConfirmationAssessmentReleasePublicationReleasePackageIdentity

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_identity,
            ConfirmationAssessmentReleasePublicationReleasePackageIdentity,
        ):
            raise TypeError(
                "release_package_identity must be ConfirmationAssessmentReleasePublicationReleasePackageIdentity"
            )

        object.__setattr__(
            self,
            "release_package_identity",
            self.release_package_identity,
        )
