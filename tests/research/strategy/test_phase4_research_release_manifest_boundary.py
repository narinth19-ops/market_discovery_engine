from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_release_manifest_boundary_exists() -> None:
    from src.research.strategy.phase4_research_release_manifest_boundary import (
        Phase4ResearchReleaseManifestBoundary,
    )

    assert is_dataclass(
        Phase4ResearchReleaseManifestBoundary
    )


def test_phase4_research_release_manifest_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_release_manifest_boundary import (
        Phase4ResearchReleaseManifestBoundary,
    )

    assert (
        Phase4ResearchReleaseManifestBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchReleaseManifestBoundary
        )
    }

    assert names == {
        "research_release_identity",
        "research_release_manifest_identity",
    }


def test_phase4_research_release_manifest_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_release_manifest_boundary import (
        Phase4ResearchReleaseManifestBoundary,
    )

    try:
        Phase4ResearchReleaseManifestBoundary(
            research_release_identity="",
            research_release_manifest_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_release_manifest_boundary_preserves_release_lineage() -> None:
    from src.research.strategy.phase4_research_release_manifest_boundary import (
        Phase4ResearchReleaseManifestBoundary,
    )

    obj = Phase4ResearchReleaseManifestBoundary(
        research_release_identity=(
            "sha256:" + "a" * 64
        ),
        research_release_manifest_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_release_identity.startswith(
        "sha256:"
    )
    assert obj.research_release_manifest_identity.startswith(
        "sha256:"
    )
