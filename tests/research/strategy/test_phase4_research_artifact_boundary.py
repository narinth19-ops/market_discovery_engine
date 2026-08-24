from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_artifact_boundary_exists() -> None:
    from src.research.strategy.phase4_research_artifact_boundary import (
        Phase4ResearchArtifactBoundary,
    )

    assert is_dataclass(Phase4ResearchArtifactBoundary)


def test_phase4_research_artifact_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_artifact_boundary import (
        Phase4ResearchArtifactBoundary,
    )

    assert Phase4ResearchArtifactBoundary.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase4ResearchArtifactBoundary)
    }

    assert names == {
        "research_scope_identity",
        "research_artifact_identity",
    }


def test_phase4_research_artifact_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_artifact_boundary import (
        Phase4ResearchArtifactBoundary,
    )

    try:
        Phase4ResearchArtifactBoundary(
            research_scope_identity="",
            research_artifact_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_artifact_boundary_preserves_scope_lineage() -> None:
    from src.research.strategy.phase4_research_artifact_boundary import (
        Phase4ResearchArtifactBoundary,
    )

    obj = Phase4ResearchArtifactBoundary(
        research_scope_identity=(
            "sha256:" + "a" * 64
        ),
        research_artifact_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_scope_identity.startswith(
        "sha256:"
    )
    assert obj.research_artifact_identity.startswith(
        "sha256:"
    )
