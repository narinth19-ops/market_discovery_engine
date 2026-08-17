from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_AGGREGATE_ATTESTATION_CONTRACT_VERSION = 1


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


def compute_confirmation_assessment_aggregate_attestation_identity(
    *,
    aggregate_identity: str,
    assessment_registry_identity: str,
    assessment_publication_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_aggregate_attestation_contract_version": (
                CONFIRMATION_ASSESSMENT_AGGREGATE_ATTESTATION_CONTRACT_VERSION
            ),
            "aggregate_identity": aggregate_identity,
            "assessment_registry_identity": (
                assessment_registry_identity
            ),
            "assessment_publication_identity": (
                assessment_publication_identity
            ),
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentAggregateAttestation:
    attestation_identity: str
    aggregate_identity: str
    assessment_registry_identity: str
    assessment_publication_identity: str


def verify_confirmation_assessment_aggregate_attestation(
    value: ConfirmationAssessmentAggregateAttestation,
) -> ConfirmationAssessmentAggregateAttestation:
    if not isinstance(
        value,
        ConfirmationAssessmentAggregateAttestation,
    ):
        raise ValueError(
            "invalid confirmation assessment aggregate attestation"
        )

    for field_name in (
        "attestation_identity",
        "aggregate_identity",
        "assessment_registry_identity",
        "assessment_publication_identity",
    ):
        _require_sha256(
            getattr(value, field_name),
            field_name,
        )

    expected = (
        compute_confirmation_assessment_aggregate_attestation_identity(
            aggregate_identity=value.aggregate_identity,
            assessment_registry_identity=(
                value.assessment_registry_identity
            ),
            assessment_publication_identity=(
                value.assessment_publication_identity
            ),
        )
    )

    if value.attestation_identity != expected:
        raise ValueError(
            "confirmation assessment aggregate attestation identity mismatch"
        )

    return value
