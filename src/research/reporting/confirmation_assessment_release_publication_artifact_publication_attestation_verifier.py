from dataclasses import dataclass

from .confirmation_assessment_release_publication_artifact_publication_attestation import (
    ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier:
    publication_attestation: ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation

    def __post_init__(self) -> None:
        if not isinstance(
            self.publication_attestation,
            ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation,
        ):
            raise TypeError(
                "publication_attestation must be ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation"
            )

        object.__setattr__(
            self,
            "publication_attestation",
            self.publication_attestation,
        )
