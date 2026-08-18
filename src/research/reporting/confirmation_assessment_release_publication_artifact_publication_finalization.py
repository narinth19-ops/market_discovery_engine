from dataclasses import dataclass

from .confirmation_assessment_release_publication_artifact_publication_attestation_verifier import (
    ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization:
    publication_attestation_verifier: ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier

    def __post_init__(self) -> None:
        if not isinstance(
            self.publication_attestation_verifier,
            ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier,
        ):
            raise TypeError(
                "publication_attestation_verifier must be ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier"
            )

        object.__setattr__(
            self,
            "publication_attestation_verifier",
            self.publication_attestation_verifier,
        )
