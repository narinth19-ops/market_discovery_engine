from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_promotion_runner import (
    ConfirmationAssessmentReleasePublicationPromotionRunner,
)


class ConfirmationAssessmentReleasePublicationFinalization:
    def __init__(
        self,
        *,
        promotion: ConfirmationAssessmentReleasePublicationPromotionRunner,
    ) -> None:
        if not isinstance(
            promotion,
            ConfirmationAssessmentReleasePublicationPromotionRunner,
        ):
            raise TypeError(
                "promotion must be ConfirmationAssessmentReleasePublicationPromotionRunner"
            )

        object.__setattr__(
            self,
            "promotion",
            promotion,
        )
