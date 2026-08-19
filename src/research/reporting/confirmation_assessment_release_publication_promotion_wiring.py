from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_execution_runner import (
    ConfirmationAssessmentReleasePublicationExecutionRunner,
)

from src.research.reporting.confirmation_assessment_release_publication_promotion import (
    ConfirmationAssessmentReleasePublicationPromotion,
)


def build_confirmation_assessment_release_publication_promotion(
    *,
    execution: ConfirmationAssessmentReleasePublicationExecutionRunner,
) -> ConfirmationAssessmentReleasePublicationPromotion:

    if not isinstance(
        execution,
        ConfirmationAssessmentReleasePublicationExecutionRunner,
    ):
        raise TypeError(
            "execution must be ConfirmationAssessmentReleasePublicationExecutionRunner"
        )

    return ConfirmationAssessmentReleasePublicationPromotion(
        execution=execution,
    )
