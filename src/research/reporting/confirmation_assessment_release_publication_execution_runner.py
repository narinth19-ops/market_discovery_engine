from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_execution import (
    ConfirmationAssessmentReleasePublicationExecution,
)


class ConfirmationAssessmentReleasePublicationExecutionRunner:
    def __init__(
        self,
        *,
        execution: ConfirmationAssessmentReleasePublicationExecution,
    ) -> None:
        if not isinstance(
            execution,
            ConfirmationAssessmentReleasePublicationExecution,
        ):
            raise TypeError(
                "execution must be ConfirmationAssessmentReleasePublicationExecution"
            )

        object.__setattr__(
            self,
            "execution",
            execution,
        )
