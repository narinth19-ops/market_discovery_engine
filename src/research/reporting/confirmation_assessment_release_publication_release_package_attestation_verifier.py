from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_release_package_attestation import (
    ConfirmationAssessmentReleasePublicationReleasePackageAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier:
    release_package_attestation: ConfirmationAssessmentReleasePublicationReleasePackageAttestation

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_attestation,
            ConfirmationAssessmentReleasePublicationReleasePackageAttestation,
        ):
            raise TypeError(
                "release_package_attestation must be ConfirmationAssessmentReleasePublicationReleasePackageAttestation"
            )

        object.__setattr__(
            self,
            "release_package_attestation",
            self.release_package_attestation,
        )
