from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication import (
    compute_confirmation_assessment_release_publication_identity,
)


def verify_confirmation_assessment_release_publication_identity(
    *,
    publication_identity: str,
    promotion: str,
    execution: str,
    authority: str,
) -> str:
    expected = (
        compute_confirmation_assessment_release_publication_identity(
            promotion=promotion,
            execution=execution,
            authority=authority,
        )
    )

    if publication_identity != expected:
        raise ValueError(
            "publication_identity does not match computed identity"
        )

    return publication_identity
