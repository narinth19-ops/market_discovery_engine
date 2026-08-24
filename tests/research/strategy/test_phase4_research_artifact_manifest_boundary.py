from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_artifact_manifest_boundary_exists() -> None:
    from src.research.strategy.phase4_research_artifact_manifest_boundary import (
        Phase4ResearchArtifactManifestBoundary,
    )

    assert is_dataclass(
        Phase4ResearchArtifactManifestBoundary
    )


def test_phase4_research_artifact_manifest_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_artifact_manifest_boundary import (
        Phase4ResearchArtifactManifestBoundary,
    )

    assert (
        Phase4ResearchArtifactManifestBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchArtifactManifestBoundary
        )
    }

    assert names == {
        "research_artifact_identity",
        "research_artifact_manifest_identity",
    }


def test_phase4_research_artifact_manifest_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_artifact_manifest_boundary import (
        Phase4ResearchArtifactManifestBoundary,
    )

    try:
        Phase4ResearchArtifactManifestBoundary(
            research_artifact_identity="",
            research_artifact_manifest_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_artifact_manifest_boundary_preserves_artifact_lineage() -> None:
    from src.research.strategy.phase4_research_artifact_manifest_boundary import (
        Phase4ResearchArtifactManifestBoundary,
    )

    obj = Phase4ResearchArtifactManifestBoundary(
        research_artifact_identity=(
            "sha256:" + "a" * 64
        ),
        research_artifact_manifest_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_artifact_identity.startswith(
        "sha256:"
    )
    assert obj.research_artifact_manifest_identity.startswith(
        "sha256:"
    )
