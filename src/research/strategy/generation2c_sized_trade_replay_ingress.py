"""Deterministic Generation-2C ingress for the frozen sized-trade replay."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
from typing import Mapping

from .generation2b_trade_level_sizing_replay import (
    GENERATION2B_REPLAY_LEDGER_IDENTITIES,
)
from .generation2b_trade_level_sizing_replay_execution_release import (
    GENERATION2B_REPLAY_PER_LEDGER_ROW_COUNTS,
)
from .generation2c_portfolio_feasibility_evaluator import ExposureTrade


GENERATION2C_REPLAY_PATH = Path(
    "results/strategy_research/generation_2b/"
    "trade_level_sizing_replay.json"
)
GENERATION2C_HISTORICAL_G2B_PATH = Path(
    "results/strategy_research/generation_2b/"
    "corrected_execution_result.json"
)
GENERATION2C_REPLAY_SHA256 = (
    "863ebbe8cf601bcca232075cd278f8888"
    "dfe38c748529fe7382ba959ca68f523"
)
GENERATION2C_REPLAY_ARTIFACT_IDENTITY = (
    "sha256:" + GENERATION2C_REPLAY_SHA256
)
GENERATION2C_REPLAY_SEMANTIC_IDENTITY = (
    "sha256:8850434c5a2d6aa21f91e53b60181c0"
    "2527566cdd1b75b49ccf69b052171a182"
)
GENERATION2C_REPLAY_AUTHORITY_IDENTITY = (
    "sha256:0da17b25695ea103e578d2678762297d"
    "f9bc34a4c082ad7155490008da61ac6f"
)
GENERATION2C_HISTORICAL_G2B_SHA256 = (
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)
GENERATION2C_HISTORICAL_G2B_ARTIFACT_IDENTITY = (
    "sha256:" + GENERATION2C_HISTORICAL_G2B_SHA256
)
GENERATION2C_HISTORICAL_G2B_SEMANTIC_IDENTITY = (
    "sha256:4afa59595084a5cf4065dcb38e4216f"
    "bd5916cb507a52ec3186bae403dad7393"
)
GENERATION2C_REPLAY_TRADE_COUNT = 584_914
GENERATION2C_STRATEGY_IDS = tuple(
    strategy_id for strategy_id, _ in GENERATION2B_REPLAY_LEDGER_IDENTITIES
)
GENERATION2C_REPLAY_TRADE_FIELDS = frozenset(
    {
        "strategy_id",
        "source_ledger_identity",
        "source_row_index",
        "signal_timestamp",
        "entry_timestamp",
        "exit_timestamp",
        "entry_price",
        "atr_at_signal",
        "atr_fraction",
        "position_multiplier",
    }
)

_EXPECTED_REPLAY_PATH = Path(
    "results/strategy_research/generation_2b/"
    "trade_level_sizing_replay.json"
)
_EXPECTED_HISTORICAL_G2B_PATH = Path(
    "results/strategy_research/generation_2b/"
    "corrected_execution_result.json"
)
_EXPECTED_REPLAY_FIELDS = frozenset(
    {
        "authorized_code_commit",
        "contract_version",
        "decimal_context",
        "generation2a_normalized_result_identity",
        "generation2b_artifact_identity",
        "generation2b_artifact_sha256",
        "generation2b_execution_manifest_identity",
        "generation2b_phase2b_batch_result_identity",
        "generation2b_semantic_result_identity",
        "generation2b_sizing_evaluator_code_identity",
        "ledger_identities",
        "replay_authority_identity",
        "semantic_result_identity",
        "strategy_hypothesis_ids",
        "target_risk_fraction",
        "trade_count",
        "trades",
    }
)
_CANONICAL_TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T"
    r"[0-9]{2}:[0-9]{2}:00\Z"
)


@dataclass(frozen=True)
class Generation2CSizedTradeReplayIngressResult:
    replay_semantic_identity: str
    replay_artifact_identity: str
    trade_count: int
    trades: tuple[ExposureTrade, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.trades, tuple):
            raise TypeError("trades must be tuple")
        if self.trade_count != len(self.trades):
            raise ValueError("trade_count does not match trades")


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _parse_timestamp(value: object, field_name: str) -> datetime:
    if not isinstance(value, str) or _CANONICAL_TIMESTAMP.fullmatch(value) is None:
        raise ValueError(f"{field_name} must be canonical naive ISO-8601 minute")
    try:
        parsed = datetime(
            int(value[0:4]),
            int(value[5:7]),
            int(value[8:10]),
            int(value[11:13]),
            int(value[14:16]),
        )
    except ValueError as error:
        raise ValueError(f"{field_name} is invalid") from error
    return parsed


def _validated_translation_values(
    row: Mapping[str, object],
) -> tuple[str, datetime, datetime, datetime, Decimal]:
    if not isinstance(row, Mapping) or frozenset(row) != (
        GENERATION2C_REPLAY_TRADE_FIELDS
    ):
        raise ValueError("replay trade structure mismatch")

    strategy_id = row["strategy_id"]
    if not isinstance(strategy_id, str) or strategy_id not in (
        GENERATION2C_STRATEGY_IDS
    ):
        raise ValueError("replay trade strategy mismatch")

    signal = _parse_timestamp(row["signal_timestamp"], "signal_timestamp")
    entry = _parse_timestamp(row["entry_timestamp"], "entry_timestamp")
    exit_ = _parse_timestamp(row["exit_timestamp"], "exit_timestamp")
    if signal >= entry:
        raise ValueError("signal timestamp must precede entry")
    if entry > exit_:
        raise ValueError("entry timestamp must not follow exit")

    multiplier_text = row["position_multiplier"]
    if not isinstance(multiplier_text, str):
        raise ValueError("position_multiplier must be exact stored string")
    try:
        multiplier = Decimal(multiplier_text)
    except InvalidOperation as error:
        raise ValueError("position_multiplier is invalid") from error
    if not multiplier.is_finite():
        raise ValueError("position_multiplier must be finite")

    return strategy_id, signal, entry, exit_, multiplier


def _translate_replay_trade(row: Mapping[str, object]) -> ExposureTrade:
    strategy_id, signal, entry, exit_, multiplier = (
        _validated_translation_values(row)
    )
    return ExposureTrade(
        strategy_id=strategy_id,
        signal_timestamp=signal,
        entry_timestamp=entry,
        exit_timestamp=exit_,
        position_multiplier=multiplier,
    )


def _translate_verified_replay_trades(
    rows: tuple[Mapping[str, object], ...],
) -> tuple[ExposureTrade, ...]:
    return tuple(_translate_replay_trade(row) for row in rows)


def _verify_replay_document(document: object) -> tuple[Mapping[str, object], ...]:
    if not isinstance(document, dict) or frozenset(document) != (
        _EXPECTED_REPLAY_FIELDS
    ):
        raise ValueError("replay artifact structure mismatch")

    exact = {
        "semantic_result_identity": GENERATION2C_REPLAY_SEMANTIC_IDENTITY,
        "replay_authority_identity": GENERATION2C_REPLAY_AUTHORITY_IDENTITY,
        "generation2b_semantic_result_identity": (
            GENERATION2C_HISTORICAL_G2B_SEMANTIC_IDENTITY
        ),
        "generation2b_artifact_identity": (
            GENERATION2C_HISTORICAL_G2B_ARTIFACT_IDENTITY
        ),
        "generation2b_artifact_sha256": (
            GENERATION2C_HISTORICAL_G2B_SHA256
        ),
        "target_risk_fraction": "0.001",
        "trade_count": GENERATION2C_REPLAY_TRADE_COUNT,
        "strategy_hypothesis_ids": list(GENERATION2C_STRATEGY_IDS),
        "ledger_identities": [
            {"strategy_id": strategy_id, "ledger_identity": ledger_identity}
            for strategy_id, ledger_identity in GENERATION2B_REPLAY_LEDGER_IDENTITIES
        ],
    }
    for field_name, expected in exact.items():
        if document[field_name] != expected:
            raise ValueError(f"{field_name} mismatch")

    trades = document["trades"]
    if not isinstance(trades, list) or len(trades) != (
        GENERATION2C_REPLAY_TRADE_COUNT
    ):
        raise ValueError("replay trade inventory mismatch")

    expected_counts = dict(GENERATION2B_REPLAY_PER_LEDGER_ROW_COUNTS)
    ledger_by_strategy = dict(GENERATION2B_REPLAY_LEDGER_IDENTITIES)
    observed_counts = {strategy_id: 0 for strategy_id in GENERATION2C_STRATEGY_IDS}
    strategy_position = 0

    for row in trades:
        _validated_translation_values(row)
        strategy_id = row["strategy_id"]
        while (
            strategy_position < len(GENERATION2C_STRATEGY_IDS)
            and strategy_id != GENERATION2C_STRATEGY_IDS[strategy_position]
        ):
            if observed_counts[GENERATION2C_STRATEGY_IDS[strategy_position]] != (
                expected_counts[GENERATION2C_STRATEGY_IDS[strategy_position]]
            ):
                raise ValueError("strategy-major replay order mismatch")
            strategy_position += 1
        if strategy_position >= len(GENERATION2C_STRATEGY_IDS):
            raise ValueError("strategy-major replay order mismatch")
        if row["source_ledger_identity"] != ledger_by_strategy[strategy_id]:
            raise ValueError("source ledger identity mismatch")
        expected_index = observed_counts[strategy_id]
        if row["source_row_index"] != expected_index:
            raise ValueError("source row provenance mismatch")
        observed_counts[strategy_id] += 1

    if tuple(observed_counts.items()) != GENERATION2B_REPLAY_PER_LEDGER_ROW_COUNTS:
        raise ValueError("per-ledger replay row count mismatch")

    return tuple(trades)


@lru_cache(maxsize=1)
def _ingest_verified_replay(
    replay_path: Path,
    replay_sha256: str,
    historical_g2b_sha256: str,
) -> Generation2CSizedTradeReplayIngressResult:
    del replay_sha256, historical_g2b_sha256
    with replay_path.open("r", encoding="utf-8") as stream:
        document = json.load(stream)

    rows = _verify_replay_document(document)
    trades = _translate_verified_replay_trades(rows)
    return Generation2CSizedTradeReplayIngressResult(
        replay_semantic_identity=GENERATION2C_REPLAY_SEMANTIC_IDENTITY,
        replay_artifact_identity=GENERATION2C_REPLAY_ARTIFACT_IDENTITY,
        trade_count=GENERATION2C_REPLAY_TRADE_COUNT,
        trades=trades,
    )


def ingest_generation2c_sized_trade_replay() -> (
    Generation2CSizedTradeReplayIngressResult
):
    """Verify frozen artifacts completely, then materialize ordered trades."""
    if GENERATION2C_REPLAY_PATH != _EXPECTED_REPLAY_PATH:
        raise ValueError("replay artifact path mismatch")
    if GENERATION2C_HISTORICAL_G2B_PATH != _EXPECTED_HISTORICAL_G2B_PATH:
        raise ValueError("historical G2B artifact path mismatch")

    replay_sha256 = _file_sha256(GENERATION2C_REPLAY_PATH)
    if replay_sha256 != GENERATION2C_REPLAY_SHA256:
        raise ValueError("replay artifact SHA-256 mismatch")
    historical_sha256 = _file_sha256(GENERATION2C_HISTORICAL_G2B_PATH)
    if historical_sha256 != GENERATION2C_HISTORICAL_G2B_SHA256:
        raise ValueError("historical G2B artifact SHA-256 mismatch")

    return _ingest_verified_replay(
        GENERATION2C_REPLAY_PATH,
        replay_sha256,
        historical_sha256,
    )
