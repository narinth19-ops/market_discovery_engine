from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_result_boundary_exists() -> None:
    from src.research.strategy.phase4_research_result_boundary import (
        Phase4ResearchResultBoundary,
    )

    assert is_dataclass(
        Phase4ResearchResultBoundary
    )


def test_phase4_research_result_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_result_boundary import (
        Phase4ResearchResultBoundary,
    )

    assert (
        Phase4ResearchResultBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchResultBoundary
        )
    }

    assert names == {
        "validated_research_artifact_identity",
        "research_result_identity",
    }


def test_phase4_research_result_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_result_boundary import (
        Phase4ResearchResultBoundary,
    )

    try:
        Phase4ResearchResultBoundary(
            validated_research_artifact_identity="",
            research_result_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_result_boundary_preserves_artifact_lineage() -> None:
    from src.research.strategy.phase4_research_result_boundary import (
        Phase4ResearchResultBoundary,
    )

    obj = Phase4ResearchResultBoundary(
        validated_research_artifact_identity=(
            "sha256:" + "a" * 64
        ),
        research_result_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.validated_research_artifact_identity.startswith(
        "sha256:"
    )
    assert obj.research_result_identity.startswith(
        "sha256:"
    )
