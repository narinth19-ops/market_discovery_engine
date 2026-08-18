from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_identity import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier:
    release_package_release_attestation_identity: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_identity,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity,
        ):
            raise TypeError(
                "release_package_release_attestation_identity must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_identity",
            self.release_package_release_attestation_identity,
        )
