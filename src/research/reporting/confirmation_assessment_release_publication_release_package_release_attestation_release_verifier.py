from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier:
    release_package_release_attestation_release: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease,
        ):
            raise TypeError(
                "release_package_release_attestation_release must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release",
            self.release_package_release_attestation_release,
        )
