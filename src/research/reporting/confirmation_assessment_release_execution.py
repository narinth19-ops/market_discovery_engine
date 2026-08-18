from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_authority import (
    ConfirmationAssessmentReleaseAuthority,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleaseExecution:
    authority: ConfirmationAssessmentReleaseAuthority

    def __init__(
        self,
        *,
        authority: ConfirmationAssessmentReleaseAuthority,
    ) -> None:
        if not isinstance(
            authority,
            ConfirmationAssessmentReleaseAuthority,
        ):
            raise TypeError(
                "authority must be ConfirmationAssessmentReleaseAuthority"
            )

        object.__setattr__(
            self,
            "authority",
            authority,
        )
