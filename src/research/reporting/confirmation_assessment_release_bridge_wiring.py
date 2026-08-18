from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_bridge import (
    ConfirmationAssessmentReleaseBridge,
)


def build_confirmation_assessment_release_bridge(
    *,
    assessment_release_identity: str,
    release_attestation_identity: str,
    publication_identity: str,
    result_identity: str,
) -> ConfirmationAssessmentReleaseBridge:
    return ConfirmationAssessmentReleaseBridge(
        assessment_release_identity=(
            assessment_release_identity
        ),
        release_attestation_identity=(
            release_attestation_identity
        ),
        publication_identity=publication_identity,
        result_identity=result_identity,
    )
