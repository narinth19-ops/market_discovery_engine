"""Canonical chronological bar assembly for strategy execution."""

from __future__ import annotations

from dataclasses import dataclass
import re

from .fixed_hypothesis_backtest import CanonicalBar


__all__ = (
    "CanonicalBarAssembly",
    "CanonicalBarPartition",
    "assemble_canonical_strategy_bars",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class CanonicalBarPartition:
    partition_identity: str
    bars: tuple[CanonicalBar, ...]

    def __post_init__(self) -> None:
        if _IDENTITY.fullmatch(self.partition_identity) is None:
            raise ValueError(
                "partition_identity must be a canonical SHA-256 identity"
            )
        if not isinstance(self.bars, tuple) or not self.bars:
            raise ValueError("bars must be a non-empty tuple")
        if not all(type(bar) is CanonicalBar for bar in self.bars):
            raise TypeError("bars must contain exact CanonicalBar instances")


@dataclass(frozen=True)
class CanonicalBarAssembly:
    bars: tuple[CanonicalBar, ...]
    source_partition_identities: tuple[str, ...]
    input_row_count: int
    output_row_count: int
    exact_duplicate_row_count: int

    def __post_init__(self) -> None:
        if any(
            left.timestamp >= right.timestamp
            for left, right in zip(self.bars, self.bars[1:])
        ):
            raise ValueError(
                "assembled bar timestamps must be strictly increasing"
            )
        if self.output_row_count != len(self.bars):
            raise ValueError("output_row_count does not match bars")
        if (
            self.input_row_count - self.exact_duplicate_row_count
            != self.output_row_count
        ):
            raise ValueError("assembly row accounting does not reconcile")


def assemble_canonical_strategy_bars(
    partitions: tuple[CanonicalBarPartition, ...],
) -> CanonicalBarAssembly:
    if not isinstance(partitions, tuple) or not partitions:
        raise ValueError("partitions must be a non-empty tuple")
    if not all(type(partition) is CanonicalBarPartition for partition in partitions):
        raise TypeError(
            "partitions must contain exact CanonicalBarPartition instances"
        )

    identities = tuple(partition.partition_identity for partition in partitions)
    if len(set(identities)) != len(identities):
        raise ValueError("partition identities must be unique")

    ordered_partitions = tuple(
        sorted(
            partitions,
            key=lambda partition: (
                min(bar.timestamp for bar in partition.bars),
                max(bar.timestamp for bar in partition.bars),
                partition.partition_identity,
            ),
        )
    )
    rows = sorted(
        (
            bar
            for partition in ordered_partitions
            for bar in partition.bars
        ),
        key=lambda bar: bar.timestamp,
    )

    bars_by_timestamp: dict[object, CanonicalBar] = {}
    exact_duplicate_row_count = 0
    for bar in rows:
        existing = bars_by_timestamp.get(bar.timestamp)
        if existing is None:
            bars_by_timestamp[bar.timestamp] = bar
            continue
        if existing != bar:
            raise ValueError(
                "conflicting duplicate timestamp "
                f"{bar.timestamp.isoformat()}"
            )
        exact_duplicate_row_count += 1

    assembled = tuple(bars_by_timestamp.values())
    return CanonicalBarAssembly(
        bars=assembled,
        source_partition_identities=tuple(
            partition.partition_identity
            for partition in ordered_partitions
        ),
        input_row_count=len(rows),
        output_row_count=len(assembled),
        exact_duplicate_row_count=exact_duplicate_row_count,
    )
