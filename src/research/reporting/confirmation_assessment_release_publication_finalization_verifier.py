from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_finalization import (
    ConfirmationAssessmentReleasePublicationFinalization,
)


class ConfirmationAssessmentReleasePublicationFinalizationVerifier:
    def __init__(
        self,
        *,
        finalization: ConfirmationAssessmentReleasePublicationFinalization,
    ) -> None:
        if not isinstance(
            finalization,
            ConfirmationAssessmentReleasePublicationFinalization,
        ):
            raise TypeError(
                "finalization must be ConfirmationAssessmentReleasePublicationFinalization"
            )

        object.__setattr__(
            self,
            "finalization",
            finalization,
        )
