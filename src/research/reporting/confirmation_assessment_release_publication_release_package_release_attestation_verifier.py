from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier:
    release_package_release_attestation: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation,
        ):
            raise TypeError(
                "release_package_release_attestation must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation",
            self.release_package_release_attestation,
        )
