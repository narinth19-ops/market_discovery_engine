from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_authority import (
    ConfirmationAssessmentReleasePublicationAuthority,
)


class ConfirmationAssessmentReleasePublicationExecution:
    def __init__(
        self,
        *,
        authority: ConfirmationAssessmentReleasePublicationAuthority,
    ) -> None:
        if not isinstance(
            authority,
            ConfirmationAssessmentReleasePublicationAuthority,
        ):
            raise TypeError(
                "authority must be ConfirmationAssessmentReleasePublicationAuthority"
            )

        object.__setattr__(
            self,
            "authority",
            authority,
        )
