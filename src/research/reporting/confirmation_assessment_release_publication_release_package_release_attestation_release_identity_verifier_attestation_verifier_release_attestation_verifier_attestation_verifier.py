import re
from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestation,
)


_SHA256_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")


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

        release_attestation_verifier = getattr(
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier",
            None,
        )
        release_attestation = getattr(
            release_attestation_verifier,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation",
            None,
        )
        release = getattr(
            release_attestation,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release",
            None,
        )
        identity_attestation_verifier = getattr(
            release,
            "release_package_release_attestation_release_identity_verifier_attestation_verifier",
            None,
        )
        identity_attestation = getattr(
            identity_attestation_verifier,
            "release_package_release_attestation_release_identity_verifier_attestation",
            None,
        )
        identity_verifier = getattr(
            identity_attestation,
            "release_package_release_attestation_release_identity_verifier",
            None,
        )
        identity_carrier = getattr(
            identity_verifier,
            "release_package_release_attestation_release_identity",
            None,
        )
        identity = getattr(
            identity_carrier,
            "release_package_release_attestation_release_identity",
            None,
        )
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
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation",
            self.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation,
        )
