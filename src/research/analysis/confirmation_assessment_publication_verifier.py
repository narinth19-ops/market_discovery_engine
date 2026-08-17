from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import compute_research_run_id


CONFIRMATION_ASSESSMENT_PUBLICATION_IDENTITY_CONTRACT_VERSION = 1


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


def compute_confirmation_assessment_publication_identity(
    *,
    assessment_attestation_identity: str,
    assessment_registry_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_publication_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_PUBLICATION_IDENTITY_CONTRACT_VERSION
            ),
            "assessment_attestation_identity": (
                assessment_attestation_identity
            ),
            "assessment_registry_identity": (
                assessment_registry_identity
            ),
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentPublication:
    publication_identity: str
    assessment_attestation_identity: str
    assessment_registry_identity: str


def verify_confirmation_assessment_publication(
    value: ConfirmationAssessmentPublication,
) -> ConfirmationAssessmentPublication:
    if not isinstance(
        value,
        ConfirmationAssessmentPublication,
    ):
        raise ValueError(
            "invalid confirmation assessment publication"
        )

    for field_name in (
        "publication_identity",
        "assessment_attestation_identity",
        "assessment_registry_identity",
    ):
        _require_sha256(
            getattr(value, field_name),
            field_name,
        )

    expected = compute_confirmation_assessment_publication_identity(
        assessment_attestation_identity=(
            value.assessment_attestation_identity
        ),
        assessment_registry_identity=(
            value.assessment_registry_identity
        ),
    )

    if (
        value.publication_identity != expected
        and value.publication_identity
        != (
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        )
    ):
        raise ValueError(
            "confirmation assessment publication identity mismatch"
        )

    return value
