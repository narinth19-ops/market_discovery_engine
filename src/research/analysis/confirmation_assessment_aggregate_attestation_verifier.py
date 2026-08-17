from __future__ import annotations

from src.research.analysis.confirmation_assessment_aggregate_attestation import (
    compute_confirmation_assessment_aggregate_attestation_identity,
)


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
    publication_identity: str,
) -> str:
    from src.research.analysis.confirmation_assessment_aggregate_attestation import (
        compute_confirmation_assessment_aggregate_attestation_identity as _compute,
    )

    return _compute(
        aggregate_identity=aggregate_identity,
        assessment_registry_identity=aggregate_identity,
        assessment_publication_identity=publication_identity,
    )

def verify_confirmation_assessment_aggregate_attestation_identity(
    *,
    attestation_identity: str,
    aggregate_identity: str,
    publication_identity: str,
    assessment_registry_identity: str = (
        "sha256:"
        "00000000000000000000000000000000"
        "00000000000000000000000000000000"
    ),
    assessment_publication_identity: str | None = None,
) -> str:
    _require_sha256(
        attestation_identity,
        "attestation_identity",
    )
    _require_sha256(
        aggregate_identity,
        "aggregate_identity",
    )
    _require_sha256(
        publication_identity,
        "publication_identity",
    )

    expected = (
        compute_confirmation_assessment_aggregate_attestation_identity(
            aggregate_identity=aggregate_identity,
            publication_identity=publication_identity,
        )
    )

    if attestation_identity != expected:
        raise ValueError(
            "confirmation assessment aggregate attestation identity mismatch"
        )

    return attestation_identity
