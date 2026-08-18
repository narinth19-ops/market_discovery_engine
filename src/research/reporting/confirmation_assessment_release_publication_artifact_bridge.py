from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_finalization_verifier import (
    ConfirmationAssessmentReleasePublicationFinalizationVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactBridge:
    finalization: ConfirmationAssessmentReleasePublicationFinalizationVerifier

    def __init__(
        self,
        *,
        finalization: ConfirmationAssessmentReleasePublicationFinalizationVerifier,
    ) -> None:
        if not isinstance(
            finalization,
            ConfirmationAssessmentReleasePublicationFinalizationVerifier,
        ):
            raise TypeError(
                "finalization must be ConfirmationAssessmentReleasePublicationFinalizationVerifier"
            )

        object.__setattr__(
            self,
            "finalization",
            finalization,
        )
