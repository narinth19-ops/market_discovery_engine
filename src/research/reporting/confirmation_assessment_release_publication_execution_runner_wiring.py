from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_execution import (
    ConfirmationAssessmentReleasePublicationExecution,
)

from src.research.reporting.confirmation_assessment_release_publication_execution_runner import (
    ConfirmationAssessmentReleasePublicationExecutionRunner,
)


def build_confirmation_assessment_release_publication_execution_runner(
    *,
    execution: ConfirmationAssessmentReleasePublicationExecution,
) -> ConfirmationAssessmentReleasePublicationExecutionRunner:

    if not isinstance(
        execution,
        ConfirmationAssessmentReleasePublicationExecution,
    ):
        raise TypeError(
            "execution must be ConfirmationAssessmentReleasePublicationExecution"
        )

    return ConfirmationAssessmentReleasePublicationExecutionRunner(
        execution=execution,
    )
