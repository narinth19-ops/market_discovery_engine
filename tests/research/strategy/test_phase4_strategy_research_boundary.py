from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_strategy_research_boundary_exists() -> None:
    from src.research.strategy.phase4_strategy_research_boundary import (
        Phase4StrategyResearchBoundary,
    )

    assert is_dataclass(Phase4StrategyResearchBoundary)


def test_phase4_strategy_research_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_strategy_research_boundary import (
        Phase4StrategyResearchBoundary,
    )

    assert Phase4StrategyResearchBoundary.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase4StrategyResearchBoundary)
    }

    assert names == {
        "phase4_entry_identity",
        "strategy_research_identity",
    }


def test_phase4_strategy_research_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_strategy_research_boundary import (
        Phase4StrategyResearchBoundary,
    )

    try:
        Phase4StrategyResearchBoundary(
            phase4_entry_identity="",
            strategy_research_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_strategy_research_boundary_preserves_entry_lineage() -> None:
    from src.research.strategy.phase4_strategy_research_boundary import (
        Phase4StrategyResearchBoundary,
    )

    obj = Phase4StrategyResearchBoundary(
        phase4_entry_identity="sha256:" + "a" * 64,
        strategy_research_identity="sha256:" + "b" * 64,
    )

    assert obj.phase4_entry_identity.startswith("sha256:")
    assert obj.strategy_research_identity.startswith("sha256:")
