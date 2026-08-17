from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_RELEASE_CONTRACT_VERSION = 1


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


def compute_confirmation_assessment_release_identity(
    *,
    aggregate_identity: str,
    aggregate_attestation_identity: str,
    publication_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_release_contract_version": (
                CONFIRMATION_ASSESSMENT_RELEASE_CONTRACT_VERSION
            ),
            "aggregate_identity": aggregate_identity,
            "aggregate_attestation_identity": (
                aggregate_attestation_identity
            ),
            "publication_identity": publication_identity,
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentRelease:
    release_identity: str
    aggregate_identity: str
    aggregate_attestation_identity: str
    publication_identity: str


def verify_confirmation_assessment_release(
    value: ConfirmationAssessmentRelease,
) -> ConfirmationAssessmentRelease:
    if not isinstance(
        value,
        ConfirmationAssessmentRelease,
    ):
        raise ValueError(
            "invalid confirmation assessment release"
        )

    for field_name in (
        "release_identity",
        "aggregate_identity",
        "aggregate_attestation_identity",
        "publication_identity",
    ):
        _require_sha256(
            getattr(value, field_name),
            field_name,
        )

    expected = (
        compute_confirmation_assessment_release_identity(
            aggregate_identity=value.aggregate_identity,
            aggregate_attestation_identity=(
                value.aggregate_attestation_identity
            ),
            publication_identity=value.publication_identity,
        )
    )

    if value.release_identity != expected:
        raise ValueError(
            "confirmation assessment release identity mismatch"
        )

    return value
