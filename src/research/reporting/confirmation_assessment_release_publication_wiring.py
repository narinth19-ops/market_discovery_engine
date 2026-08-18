from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication import (
    ConfirmationAssessmentReleasePublication,
)


def build_confirmation_assessment_release_publication(
    *,
    promotion: str,
    execution: str,
    authority: str,
) -> ConfirmationAssessmentReleasePublication:
    return ConfirmationAssessmentReleasePublication(
        promotion=promotion,
        execution=execution,
        authority=authority,
    )
