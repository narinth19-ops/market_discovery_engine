from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_promotion import (
    ConfirmationAssessmentReleasePublicationPromotion,
)


class ConfirmationAssessmentReleasePublicationPromotionRunner:
    def __init__(
        self,
        *,
        promotion: ConfirmationAssessmentReleasePublicationPromotion,
    ) -> None:
        if not isinstance(
            promotion,
            ConfirmationAssessmentReleasePublicationPromotion,
        ):
            raise TypeError(
                "promotion must be ConfirmationAssessmentReleasePublicationPromotion"
            )

        object.__setattr__(
            self,
            "promotion",
            promotion,
        )
