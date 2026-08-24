from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_publication_verification_boundary_exists() -> None:
    from src.research.strategy.phase4_research_publication_verification_boundary import (
        Phase4ResearchPublicationVerificationBoundary,
    )

    assert is_dataclass(
        Phase4ResearchPublicationVerificationBoundary
    )


def test_phase4_research_publication_verification_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_publication_verification_boundary import (
        Phase4ResearchPublicationVerificationBoundary,
    )

    assert (
        Phase4ResearchPublicationVerificationBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchPublicationVerificationBoundary
        )
    }

    assert names == {
        "publication_attestation_identity",
        "publication_verification_identity",
    }


def test_phase4_research_publication_verification_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_publication_verification_boundary import (
        Phase4ResearchPublicationVerificationBoundary,
    )

    try:
        Phase4ResearchPublicationVerificationBoundary(
            publication_attestation_identity="",
            publication_verification_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_publication_verification_boundary_preserves_attestation_lineage() -> None:
    from src.research.strategy.phase4_research_publication_verification_boundary import (
        Phase4ResearchPublicationVerificationBoundary,
    )

    obj = Phase4ResearchPublicationVerificationBoundary(
        publication_attestation_identity=(
            "sha256:" + "a" * 64
        ),
        publication_verification_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.publication_attestation_identity.startswith(
        "sha256:"
    )
    assert obj.publication_verification_identity.startswith(
        "sha256:"
    )
