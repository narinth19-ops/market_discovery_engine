from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_AGGREGATE_CONTRACT_VERSION = 1


def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be sha256 identity"
        )

    digest = value.removeprefix("sha256:")

    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must be sha256:<64 lowercase hex>"
        )


def compute_confirmation_assessment_aggregate_identity(
    *,
    confirmation_result_identity: str,
    assessment_identity: str,
    assessment_registry_identity: str,
    assessment_attestation_identity: str,
    assessment_publication_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_aggregate_contract_version": (
                CONFIRMATION_ASSESSMENT_AGGREGATE_CONTRACT_VERSION
            ),
            "confirmation_result_identity": (
                confirmation_result_identity
            ),
            "assessment_identity": assessment_identity,
            "assessment_registry_identity": (
                assessment_registry_identity
            ),
            "assessment_attestation_identity": (
                assessment_attestation_identity
            ),
            "assessment_publication_identity": (
                assessment_publication_identity
            ),
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentAggregate:
    aggregate_identity: str
    confirmation_result_identity: str
    assessment_identity: str
    assessment_registry_identity: str
    assessment_attestation_identity: str
    assessment_publication_identity: str


def verify_confirmation_assessment_aggregate(
    value: ConfirmationAssessmentAggregate,
) -> ConfirmationAssessmentAggregate:
    if not isinstance(
        value,
        ConfirmationAssessmentAggregate,
    ):
        raise ValueError(
            "invalid confirmation assessment aggregate"
        )

    for field_name in (
        "aggregate_identity",
        "confirmation_result_identity",
        "assessment_identity",
        "assessment_registry_identity",
        "assessment_attestation_identity",
        "assessment_publication_identity",
    ):
        _require_sha256(
            getattr(value, field_name),
            field_name,
        )

    expected = (
        compute_confirmation_assessment_aggregate_identity(
            confirmation_result_identity=(
                value.confirmation_result_identity
            ),
            assessment_identity=value.assessment_identity,
            assessment_registry_identity=(
                value.assessment_registry_identity
            ),
            assessment_attestation_identity=(
                value.assessment_attestation_identity
            ),
            assessment_publication_identity=(
                value.assessment_publication_identity
            ),
        )
    )

    if value.aggregate_identity != expected:
        raise ValueError(
            "confirmation assessment aggregate identity mismatch"
        )

    return value
