from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest


SHA_A = "sha256:" + "a" * 64
SHA_B = "sha256:" + "b" * 64


def _module():
    from src.research.strategy import generation2a_normalized_result

    return generation2a_normalized_result


def strategy_result(module, **overrides):
    values = dict(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        classification="N1",
        trade_count=100,
        normalized_cumulative="10",
        normalized_mean="0.1",
        active_year_count=11,
        positive_year_count=10,
        negative_year_count=1,
        early="3",
        middle="4",
        late="3",
        second_half="6",
        nonpositive_rolling_window_count=0,
        rolling_window_count=9,
        cumulative_excluding_top_one_percent="5",
        top_one_percent_count=1,
        top_one_percent_contribution="0.02",
    )
    values.update(overrides)
    return module.Generation2ANormalizedStrategyResult(**values)


def batch_result(module, **overrides):
    results = tuple(
        strategy_result(
            module,
            strategy_hypothesis_id=sid,
        )
        for sid in module.GENERATION2A_STRATEGY_IDS
    )

    values = dict(
        result_version=1,
        execution_manifest_identity=SHA_A,
        strategy_results=results,
        generation2b_research_supported=True,
    )
    values.update(overrides)

    return module.Generation2ANormalizedBatchResult(**values)


def test_generation2a_normalized_result_exists() -> None:
    module = _module()

    assert hasattr(module, "Generation2ANormalizedStrategyResult")
    assert hasattr(module, "Generation2ANormalizedBatchResult")
    assert hasattr(module, "compute_generation2a_normalized_result_identity")


def test_generation2a_normalized_result_is_frozen() -> None:
    module = _module()
    result = batch_result(module)

    with pytest.raises(FrozenInstanceError):
        result.generation2b_research_supported = False


def test_generation2a_result_requires_version_one() -> None:
    module = _module()

    with pytest.raises(ValueError):
        batch_result(module, result_version=2)


def test_generation2a_result_requires_sha256_execution_manifest_identity() -> None:
    module = _module()

    with pytest.raises(ValueError):
        batch_result(
            module,
            execution_manifest_identity="bad",
        )


def test_generation2a_result_requires_exact_family() -> None:
    module = _module()
    results = tuple(
        strategy_result(
            module,
            strategy_hypothesis_id=sid,
        )
        for sid in module.GENERATION2A_STRATEGY_IDS[:-1]
    )

    with pytest.raises(ValueError):
        batch_result(
            module,
            strategy_results=results,
        )


def test_generation2a_strategy_result_requires_valid_classification() -> None:
    module = _module()

    with pytest.raises(ValueError):
        strategy_result(
            module,
            classification="R4",
        )


def test_generation2a_strategy_result_requires_positive_trade_count() -> None:
    module = _module()

    with pytest.raises(ValueError):
        strategy_result(
            module,
            trade_count=0,
        )


def test_generation2a_family_gate_matches_n1_inventory() -> None:
    module = _module()

    results = tuple(
        strategy_result(
            module,
            strategy_hypothesis_id=sid,
            classification="N3",
        )
        for sid in module.GENERATION2A_STRATEGY_IDS
    )

    with pytest.raises(ValueError):
        batch_result(
            module,
            strategy_results=results,
            generation2b_research_supported=True,
        )


def test_generation2a_result_identity_is_deterministic() -> None:
    module = _module()

    first = module.compute_generation2a_normalized_result_identity(
        batch_result(module)
    )
    second = module.compute_generation2a_normalized_result_identity(
        batch_result(module)
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == len("sha256:") + 64


def test_generation2a_result_identity_changes_with_semantic_change() -> None:
    module = _module()

    first = module.compute_generation2a_normalized_result_identity(
        batch_result(module)
    )

    changed_results = list(
        batch_result(module).strategy_results
    )
    changed_results[0] = strategy_result(
        module,
        strategy_hypothesis_id=changed_results[0].strategy_hypothesis_id,
        normalized_cumulative="11",
    )

    second = module.compute_generation2a_normalized_result_identity(
        batch_result(
            module,
            strategy_results=tuple(changed_results),
        )
    )

    assert first != second
