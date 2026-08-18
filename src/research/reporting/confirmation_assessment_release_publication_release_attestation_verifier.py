from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_attestation import (
    ConfirmationAssessmentReleasePublicationReleaseAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier:
    release_attestation: ConfirmationAssessmentReleasePublicationReleaseAttestation

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_attestation,
            ConfirmationAssessmentReleasePublicationReleaseAttestation,
        ):
            raise TypeError(
                "release_attestation must be ConfirmationAssessmentReleasePublicationReleaseAttestation"
            )

        object.__setattr__(
            self,
            "release_attestation",
            self.release_attestation,
        )
