from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier:
    release_package_release_attestation_release_identity_verifier_attestation: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity_verifier_attestation,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity_verifier_attestation must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity_verifier_attestation",
            self.release_package_release_attestation_release_identity_verifier_attestation,
        )
