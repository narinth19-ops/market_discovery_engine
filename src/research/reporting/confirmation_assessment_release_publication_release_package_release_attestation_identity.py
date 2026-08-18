from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity:
    release_package_release_attestation_verifier: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier,
        ):
            raise TypeError(
                "release_package_release_attestation_verifier must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_verifier",
            self.release_package_release_attestation_verifier,
        )
