from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierRelease:
    release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier: ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier",
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier,
        )
