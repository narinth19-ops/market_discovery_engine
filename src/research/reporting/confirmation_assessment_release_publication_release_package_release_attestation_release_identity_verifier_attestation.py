from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation:
    release_package_release_attestation_release_identity_verifier: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity_verifier must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity_verifier",
            self.release_package_release_attestation_release_identity_verifier,
        )
