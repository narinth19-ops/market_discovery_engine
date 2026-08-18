from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_artifact_attestation_verifier import (
    ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactPackage:
    artifact_attestation: ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier

    def __init__(
        self,
        *,
        artifact_attestation: ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier,
    ) -> None:
        if not isinstance(
            artifact_attestation,
            ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier,
        ):
            raise TypeError(
                "artifact_attestation must be ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier"
            )

        object.__setattr__(
            self,
            "artifact_attestation",
            artifact_attestation,
        )
