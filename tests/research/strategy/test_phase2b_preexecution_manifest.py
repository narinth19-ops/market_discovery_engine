from __future__ import annotations

from dataclasses import fields

from src.research.strategy.phase2b_preexecution_manifest import (
    GROSS_ONLY,
    build_phase2b_preexecution_manifest,
    fixed_phase2b_metric_contract,
)


def test_metric_contract_is_deterministic_and_frozen_before_results() -> None:
    first = fixed_phase2b_metric_contract()
    second = fixed_phase2b_metric_contract()
    assert first == second
    assert first.metric_contract_identity.startswith("sha256:")
    assert first.segments == (
        ("EARLY", 2015, 2018),
        ("MIDDLE", 2019, 2022),
        ("LATE", 2023, 2026),
    )


def test_manifest_is_deterministic_complete_and_gross_only() -> None:
    first = build_phase2b_preexecution_manifest()
    second = build_phase2b_preexecution_manifest()
    assert first == second
    assert first.cost_mode == GROSS_ONLY
    assert len(first.strategy_hypothesis_identities) == 9
    assert len(first.raw_data_partitions) == 12
    assert len(first.observation_partitions) == 12
    assert first.run_manifest_identity.startswith("sha256:")
    assert first.preexecution_run_identity.startswith("sha256:")


def test_result_bearing_facts_cannot_enter_manifest_carrier() -> None:
    names = {field.name for field in fields(build_phase2b_preexecution_manifest())}
    forbidden = {"pnl", "returns", "trade_count", "event_count", "results"}
    assert names.isdisjoint(forbidden)
