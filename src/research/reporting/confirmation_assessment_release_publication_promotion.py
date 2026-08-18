from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_execution_runner import (
    ConfirmationAssessmentReleasePublicationExecutionRunner,
)


class ConfirmationAssessmentReleasePublicationPromotion:
    def __init__(
        self,
        *,
        execution: ConfirmationAssessmentReleasePublicationExecutionRunner,
    ) -> None:
        if not isinstance(
            execution,
            ConfirmationAssessmentReleasePublicationExecutionRunner,
        ):
            raise TypeError(
                "execution must be ConfirmationAssessmentReleasePublicationExecutionRunner"
            )

        object.__setattr__(
            self,
            "execution",
            execution,
        )
