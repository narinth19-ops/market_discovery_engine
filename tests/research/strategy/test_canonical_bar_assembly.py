from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from src.research.strategy.canonical_bar_assembly import (
    CanonicalBarPartition,
    assemble_canonical_strategy_bars,
)
from src.research.strategy.fixed_hypothesis_backtest import CanonicalBar


BASE = datetime(2024, 10, 27, 18, 59)
PARTITION_A = "sha256:" + "a" * 64
PARTITION_B = "sha256:" + "b" * 64


def bar(offset: int, *, close: float = 100.0) -> CanonicalBar:
    return CanonicalBar(
        timestamp=BASE + timedelta(minutes=offset),
        open=100.0,
        high=max(100.5, close),
        low=min(99.5, close),
        close=close,
    )


def partition(identity: str, bars: tuple[CanonicalBar, ...]) -> CanonicalBarPartition:
    return CanonicalBarPartition(partition_identity=identity, bars=bars)


def test_repeated_hour_is_assembled_without_losing_authorized_bars() -> None:
    first_hour = tuple(bar(offset) for offset in range(1, 61))
    repeated_hour = tuple(bar(offset) for offset in range(1, 61))
    source = partition(
        PARTITION_A,
        (bar(0), *first_hour, *repeated_hour, bar(61)),
    )

    result = assemble_canonical_strategy_bars((source,))

    assert result.bars == (bar(0), *first_hour, bar(61))
    assert result.input_row_count == 122
    assert result.output_row_count == 62
    assert result.exact_duplicate_row_count == 60
    assert all(
        left.timestamp < right.timestamp
        for left, right in zip(result.bars, result.bars[1:])
    )


def test_partition_input_order_cannot_change_output_or_lineage() -> None:
    earlier = partition(PARTITION_A, (bar(0), bar(1)))
    later = partition(PARTITION_B, (bar(2), bar(3)))

    chronological = assemble_canonical_strategy_bars((earlier, later))
    reversed_input = assemble_canonical_strategy_bars((later, earlier))

    assert reversed_input == chronological
    assert chronological.source_partition_identities == (
        PARTITION_A,
        PARTITION_B,
    )


def test_identical_cross_partition_duplicate_preserves_all_lineage() -> None:
    first = partition(PARTITION_A, (bar(0), bar(1)))
    second = partition(PARTITION_B, (bar(1), bar(2)))

    result = assemble_canonical_strategy_bars((second, first))

    assert result.bars == (bar(0), bar(1), bar(2))
    assert result.source_partition_identities == (PARTITION_A, PARTITION_B)
    assert result.input_row_count == 4
    assert result.output_row_count == 3
    assert result.exact_duplicate_row_count == 1


def test_conflicting_duplicate_fails_closed() -> None:
    first = partition(PARTITION_A, (bar(0), bar(1)))
    conflicting = partition(PARTITION_B, (bar(1, close=101.0), bar(2)))

    with pytest.raises(ValueError, match="conflicting duplicate timestamp"):
        assemble_canonical_strategy_bars((first, conflicting))


def test_duplicate_partition_lineage_fails_closed() -> None:
    with pytest.raises(ValueError, match="partition identities must be unique"):
        assemble_canonical_strategy_bars(
            (
                partition(PARTITION_A, (bar(0),)),
                partition(PARTITION_A, (bar(1),)),
            )
        )


def test_replay_is_deterministic() -> None:
    partitions = (
        partition(PARTITION_B, (bar(2), bar(3))),
        partition(PARTITION_A, (bar(0), bar(1))),
    )

    assert assemble_canonical_strategy_bars(partitions) == (
        assemble_canonical_strategy_bars(partitions)
    )
