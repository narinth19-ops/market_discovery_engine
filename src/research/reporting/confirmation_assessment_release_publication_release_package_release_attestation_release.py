from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease:
    release_package_release_attestation_identity_verifier: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_identity_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier,
        ):
            raise TypeError(
                "release_package_release_attestation_identity_verifier must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_identity_verifier",
            self.release_package_release_attestation_identity_verifier,
        )
