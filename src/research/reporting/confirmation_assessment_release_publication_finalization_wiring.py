from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_promotion_runner import (
    ConfirmationAssessmentReleasePublicationPromotionRunner,
)

from src.research.reporting.confirmation_assessment_release_publication_finalization import (
    ConfirmationAssessmentReleasePublicationFinalization,
)


def build_confirmation_assessment_release_publication_finalization(
    *,
    promotion_runner: ConfirmationAssessmentReleasePublicationPromotionRunner,
) -> ConfirmationAssessmentReleasePublicationFinalization:

    if not isinstance(
        promotion_runner,
        ConfirmationAssessmentReleasePublicationPromotionRunner,
    ):
        raise TypeError(
            "promotion_runner must be ConfirmationAssessmentReleasePublicationPromotionRunner"
        )

    return ConfirmationAssessmentReleasePublicationFinalization(
        promotion=promotion_runner,
    )
