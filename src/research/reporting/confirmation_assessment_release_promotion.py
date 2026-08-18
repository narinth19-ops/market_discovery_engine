from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_execution import (
    ConfirmationAssessmentReleaseExecution,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePromotion:
    execution: ConfirmationAssessmentReleaseExecution

    def __init__(
        self,
        *,
        execution: ConfirmationAssessmentReleaseExecution,
    ) -> None:
        if not isinstance(
            execution,
            ConfirmationAssessmentReleaseExecution,
        ):
            raise TypeError(
                "execution must be ConfirmationAssessmentReleaseExecution"
            )

        object.__setattr__(
            self,
            "execution",
            execution,
        )
