from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_publication_attestation_boundary_exists() -> None:
    from src.research.strategy.phase4_research_publication_attestation_boundary import (
        Phase4ResearchPublicationAttestationBoundary,
    )

    assert is_dataclass(
        Phase4ResearchPublicationAttestationBoundary
    )


def test_phase4_research_publication_attestation_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_publication_attestation_boundary import (
        Phase4ResearchPublicationAttestationBoundary,
    )

    assert (
        Phase4ResearchPublicationAttestationBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchPublicationAttestationBoundary
        )
    }

    assert names == {
        "research_publication_manifest_identity",
        "publication_attestation_identity",
    }


def test_phase4_research_publication_attestation_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_publication_attestation_boundary import (
        Phase4ResearchPublicationAttestationBoundary,
    )

    try:
        Phase4ResearchPublicationAttestationBoundary(
            research_publication_manifest_identity="",
            publication_attestation_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_publication_attestation_boundary_preserves_publication_lineage() -> None:
    from src.research.strategy.phase4_research_publication_attestation_boundary import (
        Phase4ResearchPublicationAttestationBoundary,
    )

    obj = Phase4ResearchPublicationAttestationBoundary(
        research_publication_manifest_identity=(
            "sha256:" + "a" * 64
        ),
        publication_attestation_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_publication_manifest_identity.startswith(
        "sha256:"
    )
    assert obj.publication_attestation_identity.startswith(
        "sha256:"
    )
