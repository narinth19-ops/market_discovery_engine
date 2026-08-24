from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.strategy.hypothesis_contract import (
    fixed_generation1_strategy_hypotheses,
)


def test_inventory_contains_exactly_nine_ordered_hypotheses() -> None:
    hypotheses = fixed_generation1_strategy_hypotheses()
    assert len(hypotheses) == 9
    assert tuple(x.strategy_hypothesis_id for x in hypotheses) == (
        "STRAT_G1_0001_V1", "STRAT_G1_0013_V1", "STRAT_G1_0002_V1",
        "STRAT_G1_0016_V1", "STRAT_G1_0019_V1", "STRAT_G1_0024_V1",
        "STRAT_G1_0027_V1", "STRAT_G1_0023_V1", "STRAT_G1_0022_V1",
    )


def test_every_hypothesis_inherits_exact_high_atr_universe() -> None:
    for hypothesis in fixed_generation1_strategy_hypotheses():
        assert hypothesis.common_universe_predicates == ("atr_regime=high",)
        assert hypothesis.complete_condition == tuple(sorted(
            hypothesis.common_universe_predicates + hypothesis.edge_predicates
        ))


def test_removing_base_or_changing_edge_predicate_changes_identity() -> None:
    hypothesis = fixed_generation1_strategy_hypotheses()[0]
    without_base = hypothesis.compute_identity(common_universe_predicates=())
    changed_edge = hypothesis.compute_identity(
        edge_predicates=hypothesis.edge_predicates[:-1] + ("pdl_distance_bucket=below",)
    )
    assert without_base != hypothesis.strategy_hypothesis_identity
    assert changed_edge != hypothesis.strategy_hypothesis_identity


def test_execution_identity_and_source_lineage_are_bound() -> None:
    hypothesis = fixed_generation1_strategy_hypotheses()[0]
    assert hypothesis.compute_identity(
        execution_contract_identity="sha256:" + "b" * 64
    ) != hypothesis.strategy_hypothesis_identity
    assert hypothesis.source_set_identity.startswith("sha256:")
    with pytest.raises(ValueError, match="strategy_hypothesis_identity"):
        replace(
            hypothesis,
            source_set_identity="sha256:" + "c" * 64,
        )
