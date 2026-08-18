from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierRelease,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation:
    release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release: ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierRelease

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierRelease,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierRelease"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release",
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release,
        )
