from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_publication_manifest_boundary_exists() -> None:
    from src.research.strategy.phase4_research_publication_manifest_boundary import (
        Phase4ResearchPublicationManifestBoundary,
    )

    assert is_dataclass(
        Phase4ResearchPublicationManifestBoundary
    )


def test_phase4_research_publication_manifest_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_publication_manifest_boundary import (
        Phase4ResearchPublicationManifestBoundary,
    )

    assert (
        Phase4ResearchPublicationManifestBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchPublicationManifestBoundary
        )
    }

    assert names == {
        "research_publication_identity",
        "research_publication_manifest_identity",
    }


def test_phase4_research_publication_manifest_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_publication_manifest_boundary import (
        Phase4ResearchPublicationManifestBoundary,
    )

    try:
        Phase4ResearchPublicationManifestBoundary(
            research_publication_identity="",
            research_publication_manifest_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_publication_manifest_boundary_preserves_publication_lineage() -> None:
    from src.research.strategy.phase4_research_publication_manifest_boundary import (
        Phase4ResearchPublicationManifestBoundary,
    )

    obj = Phase4ResearchPublicationManifestBoundary(
        research_publication_identity=(
            "sha256:" + "a" * 64
        ),
        research_publication_manifest_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_publication_identity.startswith(
        "sha256:"
    )
    assert obj.research_publication_manifest_identity.startswith(
        "sha256:"
    )
