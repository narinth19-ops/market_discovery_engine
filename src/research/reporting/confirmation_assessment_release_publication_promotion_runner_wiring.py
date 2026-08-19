from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_promotion import (
    ConfirmationAssessmentReleasePublicationPromotion,
)

from src.research.reporting.confirmation_assessment_release_publication_promotion_runner import (
    ConfirmationAssessmentReleasePublicationPromotionRunner,
)


def build_confirmation_assessment_release_publication_promotion_runner(
    *,
    promotion: ConfirmationAssessmentReleasePublicationPromotion,
) -> ConfirmationAssessmentReleasePublicationPromotionRunner:

    if not isinstance(
        promotion,
        ConfirmationAssessmentReleasePublicationPromotion,
    ):
        raise TypeError(
            "promotion must be ConfirmationAssessmentReleasePublicationPromotion"
        )

    return ConfirmationAssessmentReleasePublicationPromotionRunner(
        promotion=promotion,
    )
