"""Canonical identity owner for the Generation-1 strategy execution contract."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
import re


__all__ = (
    "StrategyExecutionContract",
    "compute_strategy_execution_contract_identity",
    "fixed_generation1_execution_contract",
    "fixed_generation3_execution_contract",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def compute_strategy_execution_contract_identity(
    *,
    contract_version: int,
    direction: int,
    entry_timing: str,
    atr_authority: str,
    take_profit_atr_multiple: float,
    stop_loss_atr_multiple: float,
    timeout_bars: int,
    repeated_signal_policy: str,
    collision_policy: str,
    gap_policy: str,
    return_convention: str,
    cost_accounting: str,
) -> str:
    preimage = {
        "atr_authority": atr_authority,
        "collision_policy": collision_policy,
        "contract_version": contract_version,
        "cost_accounting": cost_accounting,
        "direction": direction,
        "entry_timing": entry_timing,
        "gap_policy": gap_policy,
        "repeated_signal_policy": repeated_signal_policy,
        "return_convention": return_convention,
        "stop_loss_atr_multiple": stop_loss_atr_multiple,
        "take_profit_atr_multiple": take_profit_atr_multiple,
        "timeout_bars": timeout_bars,
    }
    return "sha256:" + hashlib.sha256(_canonical_bytes(preimage)).hexdigest()


@dataclass(frozen=True)
class StrategyExecutionContract:
    contract_version: int
    direction: int
    entry_timing: str
    atr_authority: str
    take_profit_atr_multiple: float
    stop_loss_atr_multiple: float
    timeout_bars: int
    repeated_signal_policy: str
    collision_policy: str
    gap_policy: str
    return_convention: str
    cost_accounting: str
    contract_identity: str

    def __post_init__(self) -> None:
        if (
            isinstance(self.contract_version, bool)
            or not isinstance(self.contract_version, int)
            or self.contract_version <= 0
        ):
            raise ValueError("contract_version must be a positive integer")
        if self.direction not in {-1, 1}:
            raise ValueError("direction must be -1 or 1")
        for name in (
            "entry_timing",
            "atr_authority",
            "repeated_signal_policy",
            "collision_policy",
            "gap_policy",
            "return_convention",
            "cost_accounting",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value:
                raise ValueError(f"{name} must be a non-empty string")
        for name in ("take_profit_atr_multiple", "stop_loss_atr_multiple"):
            value = getattr(self, name)
            if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and positive")
        if (
            isinstance(self.timeout_bars, bool)
            or not isinstance(self.timeout_bars, int)
            or self.timeout_bars <= 0
        ):
            raise ValueError("timeout_bars must be a positive integer")
        if _IDENTITY.fullmatch(self.contract_identity) is None:
            raise ValueError("contract_identity must be a canonical SHA-256 identity")
        expected = compute_strategy_execution_contract_identity(
            contract_version=self.contract_version,
            direction=self.direction,
            entry_timing=self.entry_timing,
            atr_authority=self.atr_authority,
            take_profit_atr_multiple=self.take_profit_atr_multiple,
            stop_loss_atr_multiple=self.stop_loss_atr_multiple,
            timeout_bars=self.timeout_bars,
            repeated_signal_policy=self.repeated_signal_policy,
            collision_policy=self.collision_policy,
            gap_policy=self.gap_policy,
            return_convention=self.return_convention,
            cost_accounting=self.cost_accounting,
        )
        if self.contract_identity != expected:
            raise ValueError("contract_identity does not match contract semantics")


def fixed_generation1_execution_contract() -> StrategyExecutionContract:
    values = {
        "contract_version": 1,
        "direction": -1,
        "entry_timing": "NEXT_CANONICAL_BAR_OPEN",
        "atr_authority": "CONDITION_BAR_ATR14",
        "take_profit_atr_multiple": 1.0,
        "stop_loss_atr_multiple": 1.0,
        "timeout_bars": 10,
        "repeated_signal_policy": "IGNORE_WHILE_PENDING_OR_OPEN",
        "collision_policy": "SAME_BAR_BOTH_HIT_STOP_LOSS_FIRST",
        "gap_policy": "TP_AT_BARRIER_SL_AT_ADVERSE_OPEN",
        "return_convention": "SHORT_ENTRY_MINUS_EXIT_OVER_ENTRY",
        "cost_accounting": "NET_EQUALS_GROSS_MINUS_ADDITIVE_RETURN_COSTS",
    }
    identity = compute_strategy_execution_contract_identity(**values)
    return StrategyExecutionContract(**values, contract_identity=identity)

def fixed_generation3_execution_contract() -> StrategyExecutionContract:
    values = {
        "contract_version": 1,
        "direction": -1,
        "entry_timing": "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN",
        "atr_authority": "CONDITION_BAR_ATR14",
        "take_profit_atr_multiple": 1.25,
        "stop_loss_atr_multiple": 0.90,
        "timeout_bars": 10,
        "repeated_signal_policy": "IGNORE_WHILE_PENDING_OR_OPEN",
        "collision_policy": "AMBIGUOUS_SAME_BAR_BOTH_HIT_EXCLUDE_EXPLICITLY",
        "gap_policy": "TP_AT_BARRIER_SL_AT_ADVERSE_OPEN",
        "return_convention": "SHORT_ENTRY_MINUS_EXIT_OVER_ENTRY",
        "cost_accounting": "NET_EQUALS_GROSS_MINUS_ADDITIVE_RETURN_COSTS",
    }
    identity = compute_strategy_execution_contract_identity(**values)
    return StrategyExecutionContract(**values, contract_identity=identity)
