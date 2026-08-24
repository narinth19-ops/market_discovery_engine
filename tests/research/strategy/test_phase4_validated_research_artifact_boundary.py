from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_validated_research_artifact_boundary_exists() -> None:
    from src.research.strategy.phase4_validated_research_artifact_boundary import (
        Phase4ValidatedResearchArtifactBoundary,
    )

    assert is_dataclass(
        Phase4ValidatedResearchArtifactBoundary
    )


def test_phase4_validated_research_artifact_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_validated_research_artifact_boundary import (
        Phase4ValidatedResearchArtifactBoundary,
    )

    assert (
        Phase4ValidatedResearchArtifactBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ValidatedResearchArtifactBoundary
        )
    }

    assert names == {
        "research_validation_identity",
        "validated_research_artifact_identity",
    }


def test_phase4_validated_research_artifact_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_validated_research_artifact_boundary import (
        Phase4ValidatedResearchArtifactBoundary,
    )

    try:
        Phase4ValidatedResearchArtifactBoundary(
            research_validation_identity="",
            validated_research_artifact_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_validated_research_artifact_boundary_preserves_validation_lineage() -> None:
    from src.research.strategy.phase4_validated_research_artifact_boundary import (
        Phase4ValidatedResearchArtifactBoundary,
    )

    obj = Phase4ValidatedResearchArtifactBoundary(
        research_validation_identity=(
            "sha256:" + "a" * 64
        ),
        validated_research_artifact_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_validation_identity.startswith(
        "sha256:"
    )
    assert obj.validated_research_artifact_identity.startswith(
        "sha256:"
    )
