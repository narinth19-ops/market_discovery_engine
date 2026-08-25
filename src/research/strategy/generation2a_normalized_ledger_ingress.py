"""Immutable ledger ingress for Generation-2A normalized strategy research."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Mapping
import csv
import hashlib
import re


_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")


GENERATION2A_STRATEGY_IDS = (
    "STRAT_G1_0001_V1",
    "STRAT_G1_0013_V1",
    "STRAT_G1_0002_V1",
    "STRAT_G1_0016_V1",
    "STRAT_G1_0019_V1",
    "STRAT_G1_0024_V1",
    "STRAT_G1_0027_V1",
    "STRAT_G1_0023_V1",
    "STRAT_G1_0022_V1",
)


CORRECTED_PHASE2B_LEDGER_SCHEMA = (
    "strategy_hypothesis_identity",
    "strategy_hypothesis_id",
    "source_edge_id",
    "source_candidate_identity",
    "execution_contract_identity",
    "signal_timestamp",
    "entry_timestamp",
    "exit_timestamp",
    "entry_price",
    "exit_price",
    "atr_at_signal",
    "take_profit",
    "stop_loss",
    "trade_direction",
    "holding_bars",
    "exit_reason",
    "same_bar_collision_flag",
    "gap_flag",
    "gross_price_return",
    "gross_barrier_return",
    "cost_mode",
)


def _require_sha256(value: str, name: str) -> str:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ValueError(f"{name} must be sha256 identity")
    return value


def _decimal(value: str, name: str) -> Decimal:
    try:
        result = Decimal(value)
    except Exception as exc:
        raise ValueError(f"{name} must be decimal") from exc

    if not result.is_finite():
        raise ValueError(f"{name} must be finite")

    return result


def _positive_decimal(value: str, name: str) -> Decimal:
    result = _decimal(value, name)
    if result <= 0:
        raise ValueError(f"{name} must be positive")
    return result


def _bool(value: str, name: str) -> bool:
    if value == "True":
        return True
    if value == "False":
        return False
    raise ValueError(f"{name} must be True or False")


def _positive_int(value: str, name: str) -> int:
    try:
        result = int(value)
    except Exception as exc:
        raise ValueError(f"{name} must be integer") from exc

    if result <= 0:
        raise ValueError(f"{name} must be positive")

    return result


@dataclass(frozen=True)
class Generation2ALedgerAuthority:
    phase2b_batch_result_identity: str
    ledger_identities: Mapping[str, str]

    def __post_init__(self) -> None:
        _require_sha256(
            self.phase2b_batch_result_identity,
            "phase2b_batch_result_identity",
        )

        if tuple(self.ledger_identities.keys()) != GENERATION2A_STRATEGY_IDS:
            raise ValueError(
                "ledger identities must match exact Generation-2A strategy family"
            )

        for strategy_id, identity in self.ledger_identities.items():
            if strategy_id not in GENERATION2A_STRATEGY_IDS:
                raise ValueError("unexpected strategy identity")
            _require_sha256(identity, f"{strategy_id} ledger identity")


@dataclass(frozen=True)
class Generation2ALedgerRow:
    strategy_hypothesis_id: str
    signal_timestamp: str
    entry_timestamp: str
    exit_timestamp: str
    entry_price: Decimal
    atr_at_signal: Decimal
    gross_price_return: Decimal
    gross_barrier_return: Decimal
    exit_reason: str
    holding_bars: int
    same_bar_collision_flag: bool
    gap_flag: bool
    cost_mode: str

    def __post_init__(self) -> None:
        if self.strategy_hypothesis_id not in GENERATION2A_STRATEGY_IDS:
            raise ValueError("unknown strategy hypothesis id")

        for name in (
            "entry_price",
            "atr_at_signal",
            "gross_price_return",
            "gross_barrier_return",
        ):
            value = getattr(self, name)
            if not isinstance(value, Decimal):
                raise TypeError(f"{name} must be Decimal")
            if not value.is_finite():
                raise ValueError(f"{name} must be finite")

        if self.entry_price <= 0:
            raise ValueError("entry_price must be positive")

        if self.atr_at_signal <= 0:
            raise ValueError("atr_at_signal must be positive")

        if not isinstance(self.holding_bars, int) or self.holding_bars <= 0:
            raise ValueError("holding_bars must be positive integer")

        if self.cost_mode != "GROSS_ONLY":
            raise ValueError("Generation-2A requires GROSS_ONLY ledger rows")


def compute_file_identity(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_row(
    row: dict[str, str],
    *,
    strategy_id: str,
) -> Generation2ALedgerRow:
    observed_strategy_id = row["strategy_hypothesis_id"]

    if observed_strategy_id != strategy_id:
        raise ValueError("strategy identity mismatch")

    return Generation2ALedgerRow(
        strategy_hypothesis_id=observed_strategy_id,
        signal_timestamp=row["signal_timestamp"],
        entry_timestamp=row["entry_timestamp"],
        exit_timestamp=row["exit_timestamp"],
        entry_price=_positive_decimal(
            row["entry_price"],
            "entry_price",
        ),
        atr_at_signal=_positive_decimal(
            row["atr_at_signal"],
            "atr_at_signal",
        ),
        gross_price_return=_decimal(
            row["gross_price_return"],
            "gross_price_return",
        ),
        gross_barrier_return=_decimal(
            row["gross_barrier_return"],
            "gross_barrier_return",
        ),
        exit_reason=row["exit_reason"],
        holding_bars=_positive_int(
            row["holding_bars"],
            "holding_bars",
        ),
        same_bar_collision_flag=_bool(
            row["same_bar_collision_flag"],
            "same_bar_collision_flag",
        ),
        gap_flag=_bool(
            row["gap_flag"],
            "gap_flag",
        ),
        cost_mode=row["cost_mode"],
    )


def load_generation2a_ledger(
    *,
    path: Path,
    strategy_id: str,
    expected_identity: str,
) -> tuple[Generation2ALedgerRow, ...]:
    if strategy_id not in GENERATION2A_STRATEGY_IDS:
        raise ValueError("unknown Generation-2A strategy id")

    _require_sha256(expected_identity, "expected_identity")

    actual_identity = compute_file_identity(path)
    if actual_identity != expected_identity:
        raise ValueError("ledger identity mismatch")

    with path.open(newline="") as f:
        reader = csv.DictReader(f)

        if tuple(reader.fieldnames or ()) != CORRECTED_PHASE2B_LEDGER_SCHEMA:
            raise ValueError("ledger schema mismatch")

        rows = tuple(
            _parse_row(
                row,
                strategy_id=strategy_id,
            )
            for row in reader
        )

    if not rows:
        raise ValueError("ledger must not be empty")

    return rows
