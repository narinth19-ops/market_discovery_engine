from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_identity import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier:
    release_package_release_attestation_release_identity: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity",
            self.release_package_release_attestation_release_identity,
        )
