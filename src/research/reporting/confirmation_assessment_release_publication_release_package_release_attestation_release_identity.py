from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity:
    release_package_release_attestation_release_verifier: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier,
        ):
            raise TypeError(
                "release_package_release_attestation_release_verifier must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_verifier",
            self.release_package_release_attestation_release_verifier,
        )
