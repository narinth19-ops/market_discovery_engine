import re
from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation,
)


_SHA256_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifier:
    release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation: ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation"
            )

        identity = (
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation
        )
        for field_name in (
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier",
            "release_package_release_attestation_release_identity_verifier_attestation",
            "release_package_release_attestation_release_identity_verifier",
            "release_package_release_attestation_release_identity",
            "release_package_release_attestation_release_identity",
        ):
            identity = getattr(identity, field_name, None)

        if identity is not None and (
            not isinstance(identity, str)
            or not _SHA256_PATTERN.fullmatch(identity)
        ):
            raise ValueError(
                "nested release_package_release_attestation_release_identity "
                "must be sha256:<64 lowercase hex>"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation",
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation,
        )
