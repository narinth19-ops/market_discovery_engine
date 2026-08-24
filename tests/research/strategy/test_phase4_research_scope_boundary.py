from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_research_scope_boundary_exists() -> None:
    from src.research.strategy.phase4_research_scope_boundary import (
        Phase4ResearchScopeBoundary,
    )

    assert is_dataclass(Phase4ResearchScopeBoundary)


def test_phase4_research_scope_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_research_scope_boundary import (
        Phase4ResearchScopeBoundary,
    )

    assert Phase4ResearchScopeBoundary.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase4ResearchScopeBoundary)
    }

    assert names == {
        "strategy_research_identity",
        "research_scope_identity",
    }


def test_phase4_research_scope_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_research_scope_boundary import (
        Phase4ResearchScopeBoundary,
    )

    try:
        Phase4ResearchScopeBoundary(
            strategy_research_identity="",
            research_scope_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_research_scope_boundary_preserves_research_lineage() -> None:
    from src.research.strategy.phase4_research_scope_boundary import (
        Phase4ResearchScopeBoundary,
    )

    obj = Phase4ResearchScopeBoundary(
        strategy_research_identity=(
            "sha256:" + "a" * 64
        ),
        research_scope_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.strategy_research_identity.startswith(
        "sha256:"
    )
    assert obj.research_scope_identity.startswith(
        "sha256:"
    )
