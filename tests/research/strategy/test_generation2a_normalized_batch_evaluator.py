from __future__ import annotations

from decimal import Decimal

import pytest

from src.research.strategy.generation2a_normalized_batch_evaluator import (
    Generation2ABatchResult,
    Generation2AStrategyResult,
    evaluate_generation2a_batch,
)
from src.research.strategy.generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
    Generation2ALedgerRow,
)


def row(
    strategy_id: str,
    *,
    year: int,
    value: str,
    offset: int = 0,
) -> Generation2ALedgerRow:
    day = offset + 1
    signal_timestamp = f"{year}-01-{day:02d} 00:00:00"
    entry_timestamp = f"{year}-01-{day:02d} 00:01:00"
    exit_timestamp = f"{year}-01-{day:02d} 00:02:00"

    return Generation2ALedgerRow(
        strategy_hypothesis_id=strategy_id,
        signal_timestamp=signal_timestamp,
        entry_timestamp=entry_timestamp,
        exit_timestamp=exit_timestamp,
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0.001"),
        gross_barrier_return=Decimal(value),
        exit_reason="TAKE_PROFIT",
        holding_bars=1,
        same_bar_collision_flag=False,
        gap_flag=False,
        cost_mode="GROSS_ONLY",
    )


def surviving_ledger(
    strategy_id: str,
) -> tuple[Generation2ALedgerRow, ...]:
    rows = []

    # 33 trades across all 2016-2026 evaluation years.
    # Equal positive normalized outcomes make every frozen temporal
    # partition positive and survive normalized top-1% removal.
    for year in range(2016, 2027):
        for offset in range(3):
            rows.append(
                row(
                    strategy_id,
                    year=year,
                    value="1",
                    offset=offset,
                )
            )

    return tuple(rows)


def complete_family():
    return {
        strategy_id: surviving_ledger(strategy_id)
        for strategy_id in GENERATION2A_STRATEGY_IDS
    }


def test_batch_requires_exact_complete_generation2a_family() -> None:
    ledgers = complete_family()
    ledgers.pop(GENERATION2A_STRATEGY_IDS[-1])

    with pytest.raises(ValueError, match="complete.*family"):
        evaluate_generation2a_batch(ledgers)


def test_batch_rejects_unexpected_strategy() -> None:
    ledgers = complete_family()
    ledgers["STRAT_UNEXPECTED"] = surviving_ledger(
        GENERATION2A_STRATEGY_IDS[0]
    )

    with pytest.raises(ValueError, match="complete.*family"):
        evaluate_generation2a_batch(ledgers)


def test_batch_rejects_strategy_to_ledger_mismatch() -> None:
    ledgers = complete_family()

    ledgers[GENERATION2A_STRATEGY_IDS[0]] = surviving_ledger(
        GENERATION2A_STRATEGY_IDS[1]
    )

    with pytest.raises(ValueError, match="strategy.*mismatch"):
        evaluate_generation2a_batch(ledgers)


def test_batch_preserves_frozen_family_order() -> None:
    ledgers = complete_family()

    # Deliberately reverse input insertion order.
    reversed_ledgers = dict(reversed(tuple(ledgers.items())))

    result = evaluate_generation2a_batch(reversed_ledgers)

    assert tuple(x.strategy_hypothesis_id for x in result.results) == (
        GENERATION2A_STRATEGY_IDS
    )


def test_strategy_result_contains_normalized_primary_metrics() -> None:
    result = evaluate_generation2a_batch(complete_family())

    strategy = result.results[0]

    assert isinstance(strategy, Generation2AStrategyResult)
    assert strategy.trade_count == 33
    assert strategy.normalized_cumulative == Decimal("33")
    assert strategy.normalized_mean == Decimal("1")
    assert strategy.active_year_count == 11
    assert strategy.positive_year_count == 11
    assert strategy.negative_year_count == 0


def test_strategy_result_contains_frozen_temporal_diagnostics() -> None:
    result = evaluate_generation2a_batch(complete_family())
    strategy = result.results[0]

    assert strategy.first_half > 0
    assert strategy.second_half > 0

    assert strategy.early > 0
    assert strategy.middle > 0
    assert strategy.late > 0

    assert strategy.nonpositive_rolling_window_count == 0
    assert strategy.rolling_window_count == 9


def test_strategy_result_contains_normalized_concentration() -> None:
    result = evaluate_generation2a_batch(complete_family())
    strategy = result.results[0]

    assert strategy.top_one_percent_count == 1
    assert strategy.top_five_percent_count == 2

    assert strategy.cumulative_excluding_top_one_percent == Decimal("32")
    assert strategy.cumulative_excluding_top_five_percent == Decimal("31")


def test_batch_classifies_every_strategy() -> None:
    result = evaluate_generation2a_batch(complete_family())

    assert len(result.results) == 9
    assert all(x.classification == "N1" for x in result.results)


def test_batch_generation2b_gate_is_family_level() -> None:
    result = evaluate_generation2a_batch(complete_family())

    assert isinstance(result, Generation2ABatchResult)
    assert result.generation2b_research_supported is True


def test_batch_result_is_immutable() -> None:
    result = evaluate_generation2a_batch(complete_family())

    with pytest.raises(Exception):
        result.generation2b_research_supported = False
