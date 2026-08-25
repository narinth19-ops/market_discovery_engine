"""Immutable result carrier for Generation-2A normalized strategy research."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import json
import re

from src.research.strategy.generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
)


_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")

_ALLOWED_CLASSIFICATIONS = frozenset(
    {
        "N1",
        "N2",
        "N3",
        "N4",
        "N5",
    }
)


def _require_sha256(value: str, name: str) -> str:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ValueError(f"{name} must be sha256 identity")
    return value


def _require_decimal_string(
    value: str,
    name: str,
) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be decimal string")

    try:
        parsed = Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{name} must be decimal string") from exc

    if not parsed.is_finite():
        raise ValueError(f"{name} must be finite")

    return value


def _require_nonnegative_int(
    value: int,
    name: str,
) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be integer")

    if value < 0:
        raise ValueError(f"{name} must be non-negative")

    return value


@dataclass(frozen=True)
class Generation2ANormalizedStrategyResult:
    strategy_hypothesis_id: str
    classification: str

    trade_count: int

    normalized_cumulative: str
    normalized_mean: str

    active_year_count: int
    positive_year_count: int
    negative_year_count: int

    early: str
    middle: str
    late: str
    second_half: str

    nonpositive_rolling_window_count: int
    rolling_window_count: int

    cumulative_excluding_top_one_percent: str
    top_one_percent_count: int
    top_one_percent_contribution: str

    def __post_init__(self) -> None:
        if self.strategy_hypothesis_id not in GENERATION2A_STRATEGY_IDS:
            raise ValueError(
                "unknown Generation-2A strategy hypothesis id"
            )

        if self.classification not in _ALLOWED_CLASSIFICATIONS:
            raise ValueError(
                "classification must be one of N1/N2/N3/N4/N5"
            )

        if (
            isinstance(self.trade_count, bool)
            or not isinstance(self.trade_count, int)
            or self.trade_count <= 0
        ):
            raise ValueError("trade_count must be positive integer")

        for name in (
            "active_year_count",
            "positive_year_count",
            "negative_year_count",
            "nonpositive_rolling_window_count",
            "rolling_window_count",
            "top_one_percent_count",
        ):
            _require_nonnegative_int(
                getattr(self, name),
                name,
            )

        if (
            self.positive_year_count
            + self.negative_year_count
            > self.active_year_count
        ):
            raise ValueError(
                "positive and negative year counts exceed active years"
            )

        if (
            self.nonpositive_rolling_window_count
            > self.rolling_window_count
        ):
            raise ValueError(
                "nonpositive rolling windows exceed total windows"
            )

        if self.top_one_percent_count > self.trade_count:
            raise ValueError(
                "top one percent count exceeds trade count"
            )

        for name in (
            "normalized_cumulative",
            "normalized_mean",
            "early",
            "middle",
            "late",
            "second_half",
            "cumulative_excluding_top_one_percent",
            "top_one_percent_contribution",
        ):
            _require_decimal_string(
                getattr(self, name),
                name,
            )


@dataclass(frozen=True)
class Generation2ANormalizedBatchResult:
    result_version: int
    execution_manifest_identity: str
    strategy_results: tuple[
        Generation2ANormalizedStrategyResult,
        ...,
    ]
    generation2b_research_supported: bool

    def __post_init__(self) -> None:
        if self.result_version != 1:
            raise ValueError("result_version must be 1")

        _require_sha256(
            self.execution_manifest_identity,
            "execution_manifest_identity",
        )

        observed = tuple(
            result.strategy_hypothesis_id
            for result in self.strategy_results
        )

        if observed != GENERATION2A_STRATEGY_IDS:
            raise ValueError(
                "strategy results must match exact Generation-2A family"
            )

        expected_gate = any(
            result.classification == "N1"
            for result in self.strategy_results
        )

        if self.generation2b_research_supported != expected_gate:
            raise ValueError(
                "Generation-2B research gate does not match N1 inventory"
            )


def _strategy_preimage(
    result: Generation2ANormalizedStrategyResult,
) -> dict[str, object]:
    return {
        "strategy_hypothesis_id": (
            result.strategy_hypothesis_id
        ),
        "classification": result.classification,
        "trade_count": result.trade_count,
        "normalized_cumulative": (
            result.normalized_cumulative
        ),
        "normalized_mean": result.normalized_mean,
        "active_year_count": result.active_year_count,
        "positive_year_count": result.positive_year_count,
        "negative_year_count": result.negative_year_count,
        "early": result.early,
        "middle": result.middle,
        "late": result.late,
        "second_half": result.second_half,
        "nonpositive_rolling_window_count": (
            result.nonpositive_rolling_window_count
        ),
        "rolling_window_count": (
            result.rolling_window_count
        ),
        "cumulative_excluding_top_one_percent": (
            result.cumulative_excluding_top_one_percent
        ),
        "top_one_percent_count": (
            result.top_one_percent_count
        ),
        "top_one_percent_contribution": (
            result.top_one_percent_contribution
        ),
    }


def compute_generation2a_normalized_result_identity(
    result: Generation2ANormalizedBatchResult,
) -> str:
    preimage = {
        "result_version": result.result_version,
        "execution_manifest_identity": (
            result.execution_manifest_identity
        ),
        "strategy_results": [
            _strategy_preimage(item)
            for item in result.strategy_results
        ],
        "generation2b_research_supported": (
            result.generation2b_research_supported
        ),
    }

    payload = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(payload).hexdigest()
