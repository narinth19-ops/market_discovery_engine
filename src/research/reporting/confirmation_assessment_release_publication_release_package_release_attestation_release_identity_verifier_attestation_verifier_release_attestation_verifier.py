from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifier:
    release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestation
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestation,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestation"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation",
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation,
        )
