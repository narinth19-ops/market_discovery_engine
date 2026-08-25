from datetime import datetime
from decimal import Decimal

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    ExposureTrade,
    Generation2CPairwiseOverlapResult,
    evaluate_generation2c_pairwise_overlap,
)


def exposure_trade(
    *,
    strategy_id: str,
    signal_minute: int,
    entry_minute: int,
    exit_minute: int,
    multiplier: str = "1",
) -> ExposureTrade:
    base = datetime(2025, 1, 1, 10, 0)

    return ExposureTrade(
        strategy_id=strategy_id,
        signal_timestamp=base.replace(
            minute=signal_minute,
        ),
        entry_timestamp=base.replace(
            minute=entry_minute,
        ),
        exit_timestamp=base.replace(
            minute=exit_minute,
        ),
        position_multiplier=Decimal(multiplier),
    )


def test_exposure_trade_preserves_signal_timestamp_identity():
    trade = exposure_trade(
        strategy_id="STRAT_G1_0001_V1",
        signal_minute=0,
        entry_minute=1,
        exit_minute=3,
    )

    assert trade.signal_timestamp == datetime(
        2025,
        1,
        1,
        10,
        0,
    )
    assert trade.signal_timestamp < trade.entry_timestamp


def test_pairwise_overlap_uses_exact_frozen_descriptive_semantics():
    left = (
        exposure_trade(
            strategy_id="STRAT_G1_0001_V1",
            signal_minute=0,
            entry_minute=1,
            exit_minute=3,
        ),
        exposure_trade(
            strategy_id="STRAT_G1_0001_V1",
            signal_minute=10,
            entry_minute=11,
            exit_minute=11,
        ),
    )

    right = (
        exposure_trade(
            strategy_id="STRAT_G1_0013_V1",
            signal_minute=0,
            entry_minute=2,
            exit_minute=4,
        ),
        exposure_trade(
            strategy_id="STRAT_G1_0013_V1",
            signal_minute=9,
            entry_minute=11,
            exit_minute=11,
        ),
    )

    result = evaluate_generation2c_pairwise_overlap(
        left=left,
        right=right,
    )

    assert isinstance(
        result,
        Generation2CPairwiseOverlapResult,
    )

    # signal sets:
    # left  = {10:00, 10:10}
    # right = {10:00, 10:09}
    assert result.signal_jaccard == Decimal(1) / Decimal(3)

    # entry sets:
    # left  = {10:01, 10:11}
    # right = {10:02, 10:11}
    assert result.entry_jaccard == Decimal(1) / Decimal(3)

    # inclusive exposure-minute sets:
    # left  = {01, 02, 03, 11}
    # right = {02, 03, 04, 11}
    # intersection = {02, 03, 11} = 3
    # union        = {01, 02, 03, 04, 11} = 5
    assert (
        result.exposure_minute_jaccard
        == Decimal(3) / Decimal(5)
    )

    # both exposure sets contain four unique minutes
    assert (
        result.exposure_intersection_over_smaller
        == Decimal(3) / Decimal(4)
    )


def test_pairwise_overlap_preserves_same_strategy_overlapping_trades_as_exposure_set():
    left = (
        exposure_trade(
            strategy_id="STRAT_G1_0001_V1",
            signal_minute=0,
            entry_minute=1,
            exit_minute=3,
        ),
        exposure_trade(
            strategy_id="STRAT_G1_0001_V1",
            signal_minute=1,
            entry_minute=2,
            exit_minute=4,
        ),
    )

    right = (
        exposure_trade(
            strategy_id="STRAT_G1_0013_V1",
            signal_minute=2,
            entry_minute=3,
            exit_minute=5,
        ),
    )

    result = evaluate_generation2c_pairwise_overlap(
        left=left,
        right=right,
    )

    # left exposure union = {01,02,03,04}
    # right exposure      = {03,04,05}
    assert (
        result.exposure_minute_jaccard
        == Decimal(2) / Decimal(5)
    )
    assert (
        result.exposure_intersection_over_smaller
        == Decimal(2) / Decimal(3)
    )


def test_pairwise_overlap_empty_side_returns_zero_descriptive_overlap():
    right = (
        exposure_trade(
            strategy_id="STRAT_G1_0013_V1",
            signal_minute=0,
            entry_minute=1,
            exit_minute=2,
        ),
    )

    result = evaluate_generation2c_pairwise_overlap(
        left=(),
        right=right,
    )

    assert result.signal_jaccard == Decimal(0)
    assert result.entry_jaccard == Decimal(0)
    assert result.exposure_minute_jaccard == Decimal(0)
    assert (
        result.exposure_intersection_over_smaller
        == Decimal(0)
    )


def test_exposure_trade_rejects_signal_not_before_entry():
    with pytest.raises(
        ValueError,
        match="signal timestamp must precede entry",
    ):
        exposure_trade(
            strategy_id="STRAT_G1_0001_V1",
            signal_minute=1,
            entry_minute=1,
            exit_minute=2,
        )
