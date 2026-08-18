from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_attestation_verifier import (
    ConfirmationAssessmentReleasePublicationAttestationVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationRelease:
    attestation_verifier: ConfirmationAssessmentReleasePublicationAttestationVerifier

    def __post_init__(self) -> None:
        if not isinstance(
            self.attestation_verifier,
            ConfirmationAssessmentReleasePublicationAttestationVerifier,
        ):
            raise TypeError(
                "attestation_verifier must be ConfirmationAssessmentReleasePublicationAttestationVerifier"
            )

        object.__setattr__(
            self,
            "attestation_verifier",
            self.attestation_verifier,
        )
