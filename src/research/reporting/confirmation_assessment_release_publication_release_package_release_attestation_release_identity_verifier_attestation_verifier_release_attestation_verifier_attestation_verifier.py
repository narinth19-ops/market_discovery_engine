from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier:
    release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation: ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestation

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestation,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestation"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation",
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation,
        )
