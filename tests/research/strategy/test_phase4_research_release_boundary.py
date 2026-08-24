from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_release_boundary_exists() -> None:
    from src.research.strategy.phase4_research_release_boundary import (
        Phase4ResearchReleaseBoundary,
    )

    assert is_dataclass(
        Phase4ResearchReleaseBoundary
    )


def test_phase4_research_release_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_release_boundary import (
        Phase4ResearchReleaseBoundary,
    )

    assert (
        Phase4ResearchReleaseBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchReleaseBoundary
        )
    }

    assert names == {
        "research_result_manifest_identity",
        "research_release_identity",
    }


def test_phase4_research_release_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_release_boundary import (
        Phase4ResearchReleaseBoundary,
    )

    try:
        Phase4ResearchReleaseBoundary(
            research_result_manifest_identity="",
            research_release_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_release_boundary_preserves_result_manifest_lineage() -> None:
    from src.research.strategy.phase4_research_release_boundary import (
        Phase4ResearchReleaseBoundary,
    )

    obj = Phase4ResearchReleaseBoundary(
        research_result_manifest_identity=(
            "sha256:" + "a" * 64
        ),
        research_release_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_result_manifest_identity.startswith(
        "sha256:"
    )
    assert obj.research_release_identity.startswith(
        "sha256:"
    )
