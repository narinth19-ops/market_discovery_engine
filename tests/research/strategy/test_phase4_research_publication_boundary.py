from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_publication_boundary_exists() -> None:
    from src.research.strategy.phase4_research_publication_boundary import (
        Phase4ResearchPublicationBoundary,
    )

    assert is_dataclass(
        Phase4ResearchPublicationBoundary
    )


def test_phase4_research_publication_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_publication_boundary import (
        Phase4ResearchPublicationBoundary,
    )

    assert (
        Phase4ResearchPublicationBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchPublicationBoundary
        )
    }

    assert names == {
        "research_release_manifest_identity",
        "research_publication_identity",
    }


def test_phase4_research_publication_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_publication_boundary import (
        Phase4ResearchPublicationBoundary,
    )

    try:
        Phase4ResearchPublicationBoundary(
            research_release_manifest_identity="",
            research_publication_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_publication_boundary_preserves_release_lineage() -> None:
    from src.research.strategy.phase4_research_publication_boundary import (
        Phase4ResearchPublicationBoundary,
    )

    obj = Phase4ResearchPublicationBoundary(
        research_release_manifest_identity=(
            "sha256:" + "a" * 64
        ),
        research_publication_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_release_manifest_identity.startswith(
        "sha256:"
    )
    assert obj.research_publication_identity.startswith(
        "sha256:"
    )
