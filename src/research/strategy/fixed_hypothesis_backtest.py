"""Pre-PnL deterministic evaluator for frozen strategy hypotheses."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
import math
import re

from .execution_contract import (
    StrategyExecutionContract,
    fixed_generation1_execution_contract,
)


__all__ = (
    "BacktestResult",
    "CanonicalBar",
    "EventExclusion",
    "FixedHypothesisBacktestEvaluator",
    "FrozenEdgeOccurrence",
    "FrozenStrategyHypothesis",
    "TradeExitReason",
    "TradeRecord",
    "TransactionCostConfig",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _finite_positive(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be finite and positive")
    result = float(value)
    if not math.isfinite(result) or result <= 0:
        raise ValueError(f"{name} must be finite and positive")
    return result


def _timestamp(value: object, name: str) -> datetime:
    if not isinstance(value, datetime):
        raise TypeError(f"{name} must be a datetime")
    if value.tzinfo is not None:
        raise ValueError(f"{name} must use canonical timezone-naive UTC")
    return value


@dataclass(frozen=True)
class CanonicalBar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float

    def __post_init__(self) -> None:
        _timestamp(self.timestamp, "timestamp")
        values: dict[str, float] = {}
        for name in ("open", "high", "low", "close"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be finite")
            number = float(value)
            if not math.isfinite(number):
                raise ValueError(f"{name} must be finite")
            if number <= 0:
                raise ValueError(f"{name} must be positive")
            values[name] = number
        if values["high"] < max(values["open"], values["close"], values["low"]):
            raise ValueError("high violates canonical OHLC ordering")
        if values["low"] > min(values["open"], values["close"]):
            raise ValueError("low violates canonical OHLC ordering")


@dataclass(frozen=True)
class FrozenEdgeOccurrence:
    strategy_hypothesis_id: str
    source_edge_id: str
    source_candidate_identity: str
    timestamp: datetime
    atr_at_condition: float

    def __post_init__(self) -> None:
        for name in ("strategy_hypothesis_id", "source_edge_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value:
                raise ValueError(f"{name} must be a non-empty string")
        if _IDENTITY.fullmatch(self.source_candidate_identity) is None:
            raise ValueError("source_candidate_identity must be canonical SHA-256")
        _timestamp(self.timestamp, "timestamp")
        _finite_positive(self.atr_at_condition, "atr_at_condition")


@dataclass(frozen=True)
class FrozenStrategyHypothesis:
    strategy_hypothesis_id: str
    source_edge_id: str
    source_candidate_identity: str

    def __post_init__(self) -> None:
        for name in ("strategy_hypothesis_id", "source_edge_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value:
                raise ValueError(f"{name} must be a non-empty string")
        if _IDENTITY.fullmatch(self.source_candidate_identity) is None:
            raise ValueError("source_candidate_identity must be canonical SHA-256")


@dataclass(frozen=True)
class TransactionCostConfig:
    spread_return: float = 0.0
    commission_return: float = 0.0
    slippage_return: float = 0.0
    financing_return: float = 0.0

    def __post_init__(self) -> None:
        for name in (
            "spread_return",
            "commission_return",
            "slippage_return",
            "financing_return",
        ):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be finite and non-negative")
            if not math.isfinite(float(value)) or value < 0:
                raise ValueError(f"{name} must be finite and non-negative")

    @property
    def total_return(self) -> float:
        return float(
            self.spread_return
            + self.commission_return
            + self.slippage_return
            + self.financing_return
        )


class TradeExitReason(str, Enum):
    TAKE_PROFIT = "TAKE_PROFIT"
    STOP_LOSS = "STOP_LOSS"
    SAME_BAR_BOTH_HIT_STOP_FIRST = "SAME_BAR_BOTH_HIT_STOP_FIRST"
    GAP_THROUGH_TAKE_PROFIT = "GAP_THROUGH_TAKE_PROFIT"
    GAP_THROUGH_STOP_LOSS = "GAP_THROUGH_STOP_LOSS"
    TIMEOUT = "TIMEOUT"


@dataclass(frozen=True)
class TradeRecord:
    strategy_hypothesis_id: str
    source_edge_id: str
    source_candidate_identity: str
    execution_contract_identity: str
    signal_timestamp: datetime
    entry_timestamp: datetime
    exit_timestamp: datetime
    entry_price: float
    exit_price: float
    trade_direction: int
    atr_at_signal: float
    take_profit: float
    stop_loss: float
    exit_reason: TradeExitReason
    holding_bars: int
    gross_price_return: float
    gross_barrier_return: float
    transaction_cost_return: float
    net_return: float


@dataclass(frozen=True)
class EventExclusion:
    strategy_hypothesis_id: str
    source_edge_id: str
    source_candidate_identity: str
    signal_timestamp: datetime
    reason: str


@dataclass(frozen=True)
class BacktestResult:
    execution_contract_identity: str
    trades: tuple[TradeRecord, ...]
    exclusions: tuple[EventExclusion, ...]


@dataclass
class _OpenTrade:
    event: FrozenEdgeOccurrence
    entry_timestamp: datetime
    entry_price: float
    take_profit: float
    stop_loss: float
    holding_bars: int = 0


class FixedHypothesisBacktestEvaluator:
    def __init__(self, contract: StrategyExecutionContract | None = None) -> None:
        self.contract = contract or fixed_generation1_execution_contract()

    def evaluate(
        self,
        *,
        bars: tuple[CanonicalBar, ...],
        events: tuple[FrozenEdgeOccurrence, ...],
        hypothesis: FrozenStrategyHypothesis,
        costs: TransactionCostConfig,
    ) -> BacktestResult:
        self._validate_inputs(bars, events, hypothesis)
        event_groups: dict[datetime, list[FrozenEdgeOccurrence]] = {}
        for occurrence in events:
            event_groups.setdefault(occurrence.timestamp, []).append(occurrence)

        trades: list[TradeRecord] = []
        exclusions: list[EventExclusion] = []
        pending: FrozenEdgeOccurrence | None = None
        open_trade: _OpenTrade | None = None
        last_exit_timestamp: datetime | None = None

        for current_bar in bars:
            if pending is not None:
                expected = pending.timestamp + timedelta(minutes=1)
                if current_bar.timestamp != expected:
                    exclusions.append(self._exclusion(pending, "missing_next_canonical_bar"))
                    pending = None
                else:
                    open_trade = self._open(pending, current_bar)
                    pending = None

            if open_trade is not None:
                completed = self._evaluate_bar(open_trade, current_bar, costs)
                if isinstance(completed, TradeRecord):
                    trades.append(completed)
                    last_exit_timestamp = current_bar.timestamp
                    open_trade = None
                elif isinstance(completed, EventExclusion):
                    exclusions.append(completed)
                    last_exit_timestamp = current_bar.timestamp
                    open_trade = None

            for occurrence in event_groups.get(current_bar.timestamp, ()):
                if open_trade is not None or (
                    last_exit_timestamp is not None
                    and occurrence.timestamp <= last_exit_timestamp
                ):
                    exclusions.append(self._exclusion(occurrence, "signal_while_open"))
                elif pending is not None:
                    exclusions.append(self._exclusion(occurrence, "signal_while_pending"))
                else:
                    pending = occurrence

        if pending is not None:
            exclusions.append(self._exclusion(pending, "missing_next_canonical_bar"))
        if open_trade is not None:
            exclusions.append(self._exclusion(open_trade.event, "insufficient_exit_horizon"))

        return BacktestResult(
            execution_contract_identity=self.contract.contract_identity,
            trades=tuple(trades),
            exclusions=tuple(exclusions),
        )

    def _validate_inputs(
        self,
        bars: tuple[CanonicalBar, ...],
        events: tuple[FrozenEdgeOccurrence, ...],
        hypothesis: FrozenStrategyHypothesis,
    ) -> None:
        if not isinstance(bars, tuple) or not all(isinstance(x, CanonicalBar) for x in bars):
            raise TypeError("bars must be a tuple of exact CanonicalBar instances")
        if not isinstance(events, tuple) or not all(
            isinstance(x, FrozenEdgeOccurrence) for x in events
        ):
            raise TypeError("events must be a tuple of exact FrozenEdgeOccurrence instances")
        if any(left.timestamp >= right.timestamp for left, right in zip(bars, bars[1:])):
            raise ValueError("bar timestamps must be strictly increasing")
        if any(left.timestamp > right.timestamp for left, right in zip(events, events[1:])):
            raise ValueError("event timestamps must be nondecreasing")
        for occurrence in events:
            if (
                occurrence.strategy_hypothesis_id != hypothesis.strategy_hypothesis_id
                or occurrence.source_edge_id != hypothesis.source_edge_id
                or occurrence.source_candidate_identity != hypothesis.source_candidate_identity
            ):
                raise ValueError("event lineage does not match frozen hypothesis")
        bar_timestamps = {bar.timestamp for bar in bars}
        if any(event.timestamp not in bar_timestamps for event in events):
            raise ValueError("every event must bind an exact canonical bar timestamp")

    def _open(self, occurrence: FrozenEdgeOccurrence, bar: CanonicalBar) -> _OpenTrade:
        entry = float(bar.open)
        atr = float(occurrence.atr_at_condition)
        return _OpenTrade(
            event=occurrence,
            entry_timestamp=bar.timestamp,
            entry_price=entry,
            take_profit=entry - self.contract.take_profit_atr_multiple * atr,
            stop_loss=entry + self.contract.stop_loss_atr_multiple * atr,
        )

    def _evaluate_bar(
        self,
        trade: _OpenTrade,
        bar: CanonicalBar,
        costs: TransactionCostConfig,
    ) -> TradeRecord | EventExclusion | None:
        trade.holding_bars += 1
        if bar.open >= trade.stop_loss:
            return self._record(trade, bar, float(bar.open), TradeExitReason.GAP_THROUGH_STOP_LOSS, costs)
        if bar.open <= trade.take_profit:
            return self._record(trade, bar, trade.take_profit, TradeExitReason.GAP_THROUGH_TAKE_PROFIT, costs)

        hit_tp = bar.low <= trade.take_profit
        hit_sl = bar.high >= trade.stop_loss
        if hit_tp and hit_sl:
            if (
                self.contract.collision_policy
                == "AMBIGUOUS_SAME_BAR_BOTH_HIT_EXCLUDE_EXPLICITLY"
            ):
                return self._exclude_open_trade(
                    trade,
                    "ambiguous_same_bar_barrier_ordering",
                )

            return self._record(
                trade,
                bar,
                trade.stop_loss,
                TradeExitReason.SAME_BAR_BOTH_HIT_STOP_FIRST,
                costs,
            )
        if hit_sl:
            return self._record(trade, bar, trade.stop_loss, TradeExitReason.STOP_LOSS, costs)
        if hit_tp:
            return self._record(trade, bar, trade.take_profit, TradeExitReason.TAKE_PROFIT, costs)
        if trade.holding_bars == self.contract.timeout_bars:
            return self._record(trade, bar, float(bar.close), TradeExitReason.TIMEOUT, costs)
        return None

    @staticmethod
    def _exclude_open_trade(
        trade: _OpenTrade,
        reason: str,
    ) -> EventExclusion:
        return EventExclusion(
            strategy_hypothesis_id=trade.event.strategy_hypothesis_id,
            source_edge_id=trade.event.source_edge_id,
            source_candidate_identity=trade.event.source_candidate_identity,
            signal_timestamp=trade.event.timestamp,
            reason=reason,
        )

    def _record(
        self,
        trade: _OpenTrade,
        bar: CanonicalBar,
        exit_price: float,
        reason: TradeExitReason,
        costs: TransactionCostConfig,
    ) -> TradeRecord:
        gross = (trade.entry_price - exit_price) / trade.entry_price
        barrier = (trade.entry_price - exit_price) / trade.event.atr_at_condition
        return TradeRecord(
            strategy_hypothesis_id=trade.event.strategy_hypothesis_id,
            source_edge_id=trade.event.source_edge_id,
            source_candidate_identity=trade.event.source_candidate_identity,
            execution_contract_identity=self.contract.contract_identity,
            signal_timestamp=trade.event.timestamp,
            entry_timestamp=trade.entry_timestamp,
            exit_timestamp=bar.timestamp,
            entry_price=trade.entry_price,
            exit_price=exit_price,
            trade_direction=self.contract.direction,
            atr_at_signal=trade.event.atr_at_condition,
            take_profit=trade.take_profit,
            stop_loss=trade.stop_loss,
            exit_reason=reason,
            holding_bars=trade.holding_bars,
            gross_price_return=gross,
            gross_barrier_return=barrier,
            transaction_cost_return=costs.total_return,
            net_return=gross - costs.total_return,
        )

    @staticmethod
    def _exclusion(occurrence: FrozenEdgeOccurrence, reason: str) -> EventExclusion:
        return EventExclusion(
            strategy_hypothesis_id=occurrence.strategy_hypothesis_id,
            source_edge_id=occurrence.source_edge_id,
            source_candidate_identity=occurrence.source_candidate_identity,
            signal_timestamp=occurrence.timestamp,
            reason=reason,
        )
