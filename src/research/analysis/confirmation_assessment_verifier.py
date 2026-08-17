from __future__ import annotations

from src.research.analysis.confirmation_assessment import (
    ConfirmationAssessmentRecord,
    compute_confirmation_assessment_identity,
)


def verify_confirmation_assessment(
    value: ConfirmationAssessmentRecord,
) -> ConfirmationAssessmentRecord:
    if not isinstance(
        value,
        ConfirmationAssessmentRecord,
    ):
        raise ValueError(
            "invalid confirmation assessment"
        )

    expected = compute_confirmation_assessment_identity(
        candidate_identity=value.candidate_identity,
        confirmation_result_identity=(
            value.confirmation_result_identity
        ),
        confirmation_execution_identity=(
            value.confirmation_execution_identity
        ),
        future_input_identity=(
            value.future_input_identity
        ),
        disposition=value.disposition,
    )

    if value.assessment_identity != expected:
        raise ValueError(
            "confirmation assessment identity mismatch"
        )

    return value
