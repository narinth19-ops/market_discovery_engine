from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_authority import (
    ConfirmationAssessmentReleasePublicationAuthority,
)

from src.research.reporting.confirmation_assessment_release_publication_execution import (
    ConfirmationAssessmentReleasePublicationExecution,
)


def build_confirmation_assessment_release_publication_execution(
    *,
    authority: ConfirmationAssessmentReleasePublicationAuthority,
) -> ConfirmationAssessmentReleasePublicationExecution:
    if not isinstance(
        authority,
        ConfirmationAssessmentReleasePublicationAuthority,
    ):
        raise TypeError(
            "authority must be ConfirmationAssessmentReleasePublicationAuthority"
        )

    return ConfirmationAssessmentReleasePublicationExecution(
        authority=authority,
    )
