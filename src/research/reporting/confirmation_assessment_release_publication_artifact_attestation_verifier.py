from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_artifact_attestation import (
    ConfirmationAssessmentReleasePublicationArtifactAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier:
    attestation: ConfirmationAssessmentReleasePublicationArtifactAttestation

    def __init__(
        self,
        *,
        attestation: ConfirmationAssessmentReleasePublicationArtifactAttestation,
    ) -> None:
        if not isinstance(
            attestation,
            ConfirmationAssessmentReleasePublicationArtifactAttestation,
        ):
            raise TypeError(
                "attestation must be ConfirmationAssessmentReleasePublicationArtifactAttestation"
            )

        object.__setattr__(
            self,
            "attestation",
            attestation,
        )
