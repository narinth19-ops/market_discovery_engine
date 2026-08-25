from __future__ import annotations

from datetime import datetime
from decimal import Decimal

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    GENERATION2C_STRATEGY_IDS,
    Generation2CDistributionSummary,
    Generation2CExposureEpisode,
    Generation2CFamilyConcurrencyResult,
    Generation2CPairwiseOverlapResult,
    Generation2CStrategyExposureSummary,
    Generation2CStrategyTailConcentrationResult,
    Generation2CStrategyTailContribution,
    Generation2CYearlyConcurrencySummary,
)
from src.research.strategy.generation2c_portfolio_feasibility_result import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
    Generation2CPortfolioFeasibilityResult,
)


def _distribution() -> Generation2CDistributionSummary:
    return Generation2CDistributionSummary(
        minimum=Decimal("1"),
        median=Decimal("1"),
        mean=Decimal("1"),
        p75=Decimal("1"),
        p90=Decimal("1"),
        p95=Decimal("1"),
        p99=Decimal("1"),
        p999=Decimal("1"),
        maximum=Decimal("1"),
    )


def _family() -> Generation2CFamilyConcurrencyResult:
    dist = _distribution()
    return Generation2CFamilyConcurrencyResult(
        exposure_minute_count=1,
        active_trade_count=dist,
        active_strategy_count=dist,
        summed_position_multiplier=dist,
        maximum_position_multiplier=dist,
        simultaneous_full_atr_risk_fraction=dist,
        active_strategy_ge_2_count=0,
        active_strategy_ge_3_count=0,
        active_strategy_ge_5_count=0,
        active_strategy_eq_9_count=0,
        active_strategy_ge_2_share=Decimal("0"),
        active_strategy_ge_3_share=Decimal("0"),
        active_strategy_ge_5_share=Decimal("0"),
        active_strategy_eq_9_share=Decimal("0"),
        summed_multiplier_ge_5_count=0,
        summed_multiplier_ge_10_count=0,
        summed_multiplier_ge_20_count=0,
        summed_multiplier_ge_30_count=0,
        summed_multiplier_ge_5_share=Decimal("0"),
        summed_multiplier_ge_10_share=Decimal("0"),
        summed_multiplier_ge_20_share=Decimal("0"),
        summed_multiplier_ge_30_share=Decimal("0"),
    )


def _yearly() -> tuple[tuple[int, Generation2CYearlyConcurrencySummary], ...]:
    return (
        (
            2025,
            Generation2CYearlyConcurrencySummary(
                exposure_minute_count=1,
                mean_active_trade_count=Decimal("1"),
                maximum_active_trade_count=1,
                mean_active_strategy_count=Decimal("1"),
                maximum_active_strategy_count=1,
                mean_summed_position_multiplier=Decimal("1"),
                p95_summed_position_multiplier=Decimal("1"),
                p99_summed_position_multiplier=Decimal("1"),
                maximum_summed_position_multiplier=Decimal("1"),
                maximum_simultaneous_full_atr_risk_fraction=Decimal("0.001"),
            ),
        ),
    )


def _strategy_exposure() -> tuple[Generation2CStrategyExposureSummary, ...]:
    return tuple(
        Generation2CStrategyExposureSummary(
            strategy_hypothesis_id=strategy_id,
            trade_count=1,
            exposed_minute_count=1,
            family_exposure_minute_share=Decimal("1"),
            maximum_concurrent_trade_count=1,
            maximum_summed_position_multiplier=Decimal("1"),
            mean_active_position_multiplier=Decimal("1"),
            median_active_position_multiplier=Decimal("1"),
        )
        for strategy_id in GENERATION2C_STRATEGY_IDS
    )


def _pairwise() -> tuple[
    tuple[
        str,
        str,
        Generation2CPairwiseOverlapResult,
    ],
    ...,
]:
    items = []
    for left_index, left in enumerate(GENERATION2C_STRATEGY_IDS):
        for right in GENERATION2C_STRATEGY_IDS[left_index + 1:]:
            items.append(
                (
                    left,
                    right,
                    Generation2CPairwiseOverlapResult(
                        signal_jaccard=Decimal("0"),
                        entry_jaccard=Decimal("0"),
                        exposure_minute_jaccard=Decimal("0"),
                        exposure_intersection_over_smaller=Decimal("0"),
                    ),
                )
            )
    return tuple(items)


def _tail() -> Generation2CStrategyTailConcentrationResult:
    contributions = tuple(
        Generation2CStrategyTailContribution(
            strategy_id=strategy_id,
            p95_contribution_count=0,
            p95_contribution_share=Decimal("0"),
            p99_contribution_count=0,
            p99_contribution_share=Decimal("0"),
        )
        for strategy_id in sorted(GENERATION2C_STRATEGY_IDS)
    )

    return Generation2CStrategyTailConcentrationResult(
        p95_threshold=Decimal("1"),
        p99_threshold=Decimal("1"),
        p95_exposure_minute_count=1,
        p99_exposure_minute_count=1,
        strategy_contributions=contributions,
    )


def _episodes() -> tuple[Generation2CExposureEpisode, ...]:
    return (
        Generation2CExposureEpisode(
            start_timestamp=datetime(2025, 1, 1, 10, 0),
            end_timestamp=datetime(2025, 1, 1, 10, 0),
            duration_minutes=1,
            peak_active_trade_count=1,
            peak_active_strategy_count=1,
            peak_summed_position_multiplier=Decimal("1"),
            peak_simultaneous_full_atr_risk_fraction=Decimal("0.001"),
            participating_strategy_ids=(
                GENERATION2C_STRATEGY_IDS[0],
            ),
        ),
    )


def _result(**changes) -> Generation2CPortfolioFeasibilityResult:
    values = {
        "result_version": 1,
        "generation2b_semantic_identity": (
            GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
        ),
        "generation2b_artifact_identity": (
            GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
        ),
        "target_risk_fraction": "0.001",
        "strategy_hypothesis_ids": GENERATION2C_STRATEGY_IDS,
        "family_concurrency": _family(),
        "yearly_concurrency": _yearly(),
        "strategy_exposure": _strategy_exposure(),
        "pairwise_overlap": _pairwise(),
        "strategy_tail_concentration": _tail(),
        "contiguous_exposure_episodes": _episodes(),
    }
    values.update(changes)
    return Generation2CPortfolioFeasibilityResult(**values)


def test_canonical_result_accepts_exact_nested_evaluator_types() -> None:
    result = _result()

    assert isinstance(
        result.family_concurrency,
        Generation2CFamilyConcurrencyResult,
    )
    assert len(result.pairwise_overlap) == 36


def test_family_concurrency_requires_exact_nested_type() -> None:
    with pytest.raises(TypeError):
        _result(family_concurrency=())


def test_yearly_concurrency_requires_ascending_unique_years() -> None:
    yearly = _yearly()[0][1]

    with pytest.raises(ValueError):
        _result(
            yearly_concurrency=(
                (2026, yearly),
                (2025, yearly),
            )
        )

    with pytest.raises(ValueError):
        _result(
            yearly_concurrency=(
                (2025, yearly),
                (2025, yearly),
            )
        )


def test_yearly_concurrency_requires_exact_nested_type() -> None:
    with pytest.raises(TypeError):
        _result(
            yearly_concurrency=((2025, object()),)
        )


def test_strategy_exposure_requires_exact_family_and_order() -> None:
    values = _strategy_exposure()

    with pytest.raises(ValueError):
        _result(strategy_exposure=values[:-1])

    with pytest.raises(ValueError):
        _result(strategy_exposure=tuple(reversed(values)))


def test_pairwise_overlap_requires_complete_36_pair_family() -> None:
    values = _pairwise()

    assert len(values) == 36

    with pytest.raises(ValueError):
        _result(pairwise_overlap=values[:-1])


def test_pairwise_overlap_rejects_reversed_duplicate_pair() -> None:
    values = list(_pairwise())
    left, right, overlap = values[0]

    values[0] = (
        right,
        left,
        overlap,
    )

    with pytest.raises(ValueError):
        _result(pairwise_overlap=tuple(values))


def test_tail_concentration_requires_exact_nested_type() -> None:
    with pytest.raises(TypeError):
        _result(strategy_tail_concentration=())


def test_episode_collection_requires_exact_nested_types() -> None:
    with pytest.raises(TypeError):
        _result(contiguous_exposure_episodes=(object(),))


def test_episode_collection_requires_canonical_order() -> None:
    first = Generation2CExposureEpisode(
        start_timestamp=datetime(2025, 1, 1, 10, 0),
        end_timestamp=datetime(2025, 1, 1, 10, 0),
        duration_minutes=1,
        peak_active_trade_count=1,
        peak_active_strategy_count=1,
        peak_summed_position_multiplier=Decimal("1"),
        peak_simultaneous_full_atr_risk_fraction=Decimal("0.001"),
        participating_strategy_ids=(
            GENERATION2C_STRATEGY_IDS[0],
        ),
    )
    second = Generation2CExposureEpisode(
        start_timestamp=datetime(2025, 1, 1, 11, 0),
        end_timestamp=datetime(2025, 1, 1, 11, 0),
        duration_minutes=1,
        peak_active_trade_count=1,
        peak_active_strategy_count=1,
        peak_summed_position_multiplier=Decimal("1"),
        peak_simultaneous_full_atr_risk_fraction=Decimal("0.001"),
        participating_strategy_ids=(
            GENERATION2C_STRATEGY_IDS[0],
        ),
    )

    with pytest.raises(ValueError):
        _result(
            contiguous_exposure_episodes=(
                second,
                first,
            )
        )
