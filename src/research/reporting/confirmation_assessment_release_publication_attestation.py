from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication import (
    ConfirmationAssessmentReleasePublication,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationAttestation:
    publication: ConfirmationAssessmentReleasePublication

    def __post_init__(self) -> None:
        if not isinstance(
            self.publication,
            ConfirmationAssessmentReleasePublication,
        ):
            raise TypeError(
                "publication must be ConfirmationAssessmentReleasePublication"
            )

        object.__setattr__(
            self,
            "publication",
            self.publication,
        )
