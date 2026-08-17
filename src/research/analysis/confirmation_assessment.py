from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if (
        not isinstance(value, str)
        or not value.startswith("sha256:")
        or len(value.removeprefix("sha256:")) != 64
        or any(
            c not in "0123456789abcdef"
            for c in value.removeprefix("sha256:")
        )
    ):
        raise ValueError(
            f"{field_name} must use sha256:<64 lowercase hex>"
        )


def compute_confirmation_assessment_identity(
    *,
    candidate_identity: str,
    confirmation_result_identity: str,
    confirmation_execution_identity: str,
    future_input_identity: str,
    disposition: str,
) -> str:
    if not candidate_identity:
        raise ValueError(
            "candidate_identity must not be empty"
        )

    _require_sha256(
        confirmation_result_identity,
        "confirmation_result_identity",
    )
    _require_sha256(
        confirmation_execution_identity,
        "confirmation_execution_identity",
    )
    _require_sha256(
        future_input_identity,
        "future_input_identity",
    )

    if not disposition:
        raise ValueError(
            "disposition must not be empty"
        )

    return compute_research_run_id(
        {
            "candidate_identity": candidate_identity,
            "confirmation_result_identity": (
                confirmation_result_identity
            ),
            "confirmation_execution_identity": (
                confirmation_execution_identity
            ),
            "future_input_identity": future_input_identity,
            "disposition": disposition,
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentRecord:
    candidate_identity: str
    confirmation_result_identity: str
    confirmation_execution_identity: str
    future_input_identity: str
    disposition: str
    assessment_identity: str

    def __post_init__(self) -> None:
        expected = (
            compute_confirmation_assessment_identity(
                candidate_identity=self.candidate_identity,
                confirmation_result_identity=(
                    self.confirmation_result_identity
                ),
                confirmation_execution_identity=(
                    self.confirmation_execution_identity
                ),
                future_input_identity=(
                    self.future_input_identity
                ),
                disposition=self.disposition,
            )
        )

        if self.assessment_identity != expected:
            raise ValueError(
                "assessment_identity mismatch"
            )
