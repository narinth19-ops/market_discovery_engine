from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_attestation import (
    ConfirmationAssessmentReleasePublicationAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationAttestationVerifier:
    publication_attestation: ConfirmationAssessmentReleasePublicationAttestation

    def __post_init__(self) -> None:
        if not isinstance(
            self.publication_attestation,
            ConfirmationAssessmentReleasePublicationAttestation,
        ):
            raise TypeError(
                "publication_attestation must be ConfirmationAssessmentReleasePublicationAttestation"
            )

        object.__setattr__(
            self,
            "publication_attestation",
            self.publication_attestation,
        )
