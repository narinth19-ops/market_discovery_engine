from __future__ import annotations

from dataclasses import FrozenInstanceError
from decimal import Decimal

import pytest

from src.research.strategy.generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
    Generation2ALedgerRow,
)


def _row(
    strategy_id: str,
    *,
    year: int = 2020,
    gross_barrier_return: str = "1",
    atr_at_signal: str = "10",
    entry_price: str = "2000",
) -> Generation2ALedgerRow:
    atr = Decimal(atr_at_signal)
    entry = Decimal(entry_price)
    barrier = Decimal(gross_barrier_return)

    return Generation2ALedgerRow(
        strategy_hypothesis_id=strategy_id,
        signal_timestamp=f"{year}-01-01T00:00:00",
        entry_timestamp=f"{year}-01-01T00:01:00",
        exit_timestamp=f"{year}-01-01T00:02:00",
        exit_reason="TAKE_PROFIT",
        entry_price=entry,
        atr_at_signal=atr,
        gross_price_return=barrier * atr / entry,
        gross_barrier_return=barrier,
        holding_bars=1,
        same_bar_collision_flag=False,
        gap_flag=False,
        cost_mode="GROSS_ONLY",
    )


def _family():
    return {
        strategy_id: (
            _row(
                strategy_id,
                year=2020,
                gross_barrier_return="1",
            ),
            _row(
                strategy_id,
                year=2021,
                gross_barrier_return="-0.5",
            ),
        )
        for strategy_id in GENERATION2A_STRATEGY_IDS
    }


def _module():
    from src.research.strategy import (
        generation2b_risk_normalized_sizing_batch_evaluator,
    )

    return generation2b_risk_normalized_sizing_batch_evaluator


def test_batch_surface_exists() -> None:
    module = _module()

    assert hasattr(module, "Generation2BSizingStrategyResult")
    assert hasattr(module, "Generation2BSizingBatchResult")
    assert hasattr(module, "evaluate_generation2b_sizing_batch")


def test_batch_requires_complete_frozen_family() -> None:
    module = _module()
    family = _family()
    family.pop(GENERATION2A_STRATEGY_IDS[-1])

    with pytest.raises(ValueError):
        module.evaluate_generation2b_sizing_batch(family)


def test_batch_rejects_unknown_strategy() -> None:
    module = _module()
    family = _family()
    family["UNKNOWN"] = family[GENERATION2A_STRATEGY_IDS[0]]

    with pytest.raises(ValueError):
        module.evaluate_generation2b_sizing_batch(family)


def test_batch_preserves_frozen_family_order() -> None:
    module = _module()
    family = _family()

    reversed_family = dict(reversed(tuple(family.items())))

    result = module.evaluate_generation2b_sizing_batch(
        reversed_family,
    )

    assert tuple(
        item.strategy_hypothesis_id
        for item in result.results
    ) == GENERATION2A_STRATEGY_IDS


def test_strategy_result_contains_sizing_diagnostics() -> None:
    module = _module()

    result = module.evaluate_generation2b_sizing_batch(
        _family(),
    )

    first = result.results[0]

    assert first.trade_count == 2

    assert first.minimum_position_multiplier == Decimal("0.2")
    assert first.maximum_position_multiplier == Decimal("0.2")
    assert first.mean_position_multiplier == Decimal("0.2")
    assert first.median_position_multiplier == Decimal("0.2")

    assert first.minimum_atr_fraction == Decimal("0.005")
    assert first.maximum_atr_fraction == Decimal("0.005")


def test_strategy_result_contains_gross_sized_metrics() -> None:
    module = _module()

    result = module.evaluate_generation2b_sizing_batch(
        _family(),
    )

    first = result.results[0]

    assert first.gross_sized_cumulative == Decimal("0.0005")
    assert first.gross_sized_mean == Decimal("0.00025")


def test_batch_sized_return_is_exact_scalar_transform() -> None:
    module = _module()

    result = module.evaluate_generation2b_sizing_batch(
        _family(),
    )

    first = result.results[0]

    assert first.normalized_cumulative == Decimal("0.5")
    assert first.gross_sized_cumulative == (
        first.normalized_cumulative
        * Decimal("0.001")
    )


def test_batch_exposes_target_risk_fraction() -> None:
    module = _module()

    result = module.evaluate_generation2b_sizing_batch(
        _family(),
    )

    assert result.target_risk_fraction == Decimal("0.001")


def test_batch_result_is_immutable() -> None:
    module = _module()

    result = module.evaluate_generation2b_sizing_batch(
        _family(),
    )

    with pytest.raises(
        (FrozenInstanceError, AttributeError),
    ):
        result.target_risk_fraction = Decimal("0.002")


def test_strategy_result_is_immutable() -> None:
    module = _module()

    result = module.evaluate_generation2b_sizing_batch(
        _family(),
    )

    with pytest.raises(
        (FrozenInstanceError, AttributeError),
    ):
        result.results[0].trade_count = 99
