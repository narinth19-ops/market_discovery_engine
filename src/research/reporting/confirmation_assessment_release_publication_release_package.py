from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_attestation_verifier import (
    ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackage:
    release_attestation_verifier: ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_attestation_verifier,
            ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier,
        ):
            raise TypeError(
                "release_attestation_verifier must be ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier"
            )

        object.__setattr__(
            self,
            "release_attestation_verifier",
            self.release_attestation_verifier,
        )
