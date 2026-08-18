from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_identity import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation:
    release_package_release_identity: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_identity,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity,
        ):
            raise TypeError(
                "release_package_release_identity must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity"
            )
