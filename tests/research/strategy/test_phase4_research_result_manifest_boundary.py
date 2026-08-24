from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_result_manifest_boundary_exists() -> None:
    from src.research.strategy.phase4_research_result_manifest_boundary import (
        Phase4ResearchResultManifestBoundary,
    )

    assert is_dataclass(
        Phase4ResearchResultManifestBoundary
    )


def test_phase4_research_result_manifest_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_result_manifest_boundary import (
        Phase4ResearchResultManifestBoundary,
    )

    assert (
        Phase4ResearchResultManifestBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ResearchResultManifestBoundary
        )
    }

    assert names == {
        "research_result_identity",
        "research_result_manifest_identity",
    }


def test_phase4_research_result_manifest_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_result_manifest_boundary import (
        Phase4ResearchResultManifestBoundary,
    )

    try:
        Phase4ResearchResultManifestBoundary(
            research_result_identity="",
            research_result_manifest_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_result_manifest_boundary_preserves_result_lineage() -> None:
    from src.research.strategy.phase4_research_result_manifest_boundary import (
        Phase4ResearchResultManifestBoundary,
    )

    obj = Phase4ResearchResultManifestBoundary(
        research_result_identity=(
            "sha256:" + "a" * 64
        ),
        research_result_manifest_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.research_result_identity.startswith(
        "sha256:"
    )
    assert obj.research_result_manifest_identity.startswith(
        "sha256:"
    )
