from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_validation_boundary_exists() -> None:
    from src.research.strategy.phase4_research_validation_boundary import (
        Phase4ResearchValidationBoundary,
    )

    assert is_dataclass(
        Phase4ResearchValidationBoundary
    )


def test_phase4_research_validation_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_validation_boundary import (
        Phase4ResearchValidationBoundary,
    )

    assert (
        Phase4ResearchValidationBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchValidationBoundary
        )
    }

    assert names == {
        "research_artifact_manifest_identity",
        "research_validation_identity",
    }


def test_phase4_research_validation_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_validation_boundary import (
        Phase4ResearchValidationBoundary,
    )

    try:
        Phase4ResearchValidationBoundary(
            research_artifact_manifest_identity="",
            research_validation_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_validation_boundary_preserves_manifest_lineage() -> None:
    from src.research.strategy.phase4_research_validation_boundary import (
        Phase4ResearchValidationBoundary,
    )

    obj = Phase4ResearchValidationBoundary(
        research_artifact_manifest_identity=(
            "sha256:" + "a" * 64
        ),
        research_validation_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_artifact_manifest_identity.startswith(
        "sha256:"
    )
    assert obj.research_validation_identity.startswith(
        "sha256:"
    )
