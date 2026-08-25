"""Deterministic Generation-2B trade-level sizing replay boundary."""

from __future__ import annotations

from dataclasses import dataclass, fields, replace
from datetime import datetime
from decimal import (
    Clamped,
    Context,
    Decimal,
    DivisionByZero,
    FloatOperation,
    Inexact,
    InvalidOperation,
    Overflow,
    ROUND_HALF_EVEN,
    Rounded,
    Subnormal,
    Underflow,
    localcontext,
)
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Mapping


GENERATION2B_REPLAY_AUTHORITY_IDENTITY = (
    "sha256:0da17b25695ea103e578d2678762297d"
    "f9bc34a4c082ad7155490008da61ac6f"
)
GENERATION2B_EXECUTION_MANIFEST_IDENTITY = (
    "sha256:d9b48ce549102049cace185852ae1a926"
    "c0eb604b92d40854bdb76c9888a3cfc"
)
GENERATION2A_NORMALIZED_RESULT_IDENTITY = (
    "sha256:6f3fe56780e5b203bf7bc7034561859d"
    "961bede85a342ce871b38a6cbf4517e9"
)
GENERATION2B_PHASE2B_BATCH_RESULT_IDENTITY = (
    "sha256:c4f72c963e320bc6a5e4c0c910519d5"
    "3af61667a315705fe19019ed700fb8ed0"
)
GENERATION2B_SIZING_EVALUATOR_CODE_IDENTITY = (
    "sha256:a6fd8d72e6a286064349ada84fee0fe5"
    "71cd5e60dfe149f35caa3511eef33a5b"
)
GENERATION2B_SEMANTIC_RESULT_IDENTITY = (
    "sha256:4afa59595084a5cf4065dcb38e4216f"
    "bd5916cb507a52ec3186bae403dad7393"
)
GENERATION2B_ARTIFACT_IDENTITY = (
    "sha256:2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)
GENERATION2B_ARTIFACT_SHA256 = (
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)
GENERATION2B_REPLAY_TARGET_RISK_FRACTION = "0.001"
GENERATION2B_REPLAY_SOURCE_ROW_COUNT = 584_914

GENERATION2B_REPLAY_STRATEGY_IDS = (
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

GENERATION2B_REPLAY_LEDGER_IDENTITIES = (
    (
        "STRAT_G1_0001_V1",
        "sha256:e9f9985b2d2bcd8895ea2ae6a78a14ea"
        "fd8c78f7fde0965c4a19591bd08942f3",
    ),
    (
        "STRAT_G1_0013_V1",
        "sha256:88823b7f068cb3a7a500f66b026bbf70"
        "9482dea32f5e4d23a1fb9ba85700628c",
    ),
    (
        "STRAT_G1_0002_V1",
        "sha256:5ea839fda066d9b8116f2fe9f2833253"
        "06d841b9f51e8d9a013df751c805ed5b",
    ),
    (
        "STRAT_G1_0016_V1",
        "sha256:1914ec65262203981fab756fcb4a4102e"
        "dc8ef2c46e3e00df798f60f9a353911",
    ),
    (
        "STRAT_G1_0019_V1",
        "sha256:4012627caa347c74b5254e308b7ebcb9"
        "9f0e617ea180f152f9fd06f4081e981e",
    ),
    (
        "STRAT_G1_0024_V1",
        "sha256:27c5edfc8336cb55550d812d75515640"
        "4fe9e074fcb02c42c96e9b6a263f7271",
    ),
    (
        "STRAT_G1_0027_V1",
        "sha256:d979bece61f5c10d116b665eb367940d"
        "f1d34439a6f06c8b8a0bfe70fb2c3aeb",
    ),
    (
        "STRAT_G1_0023_V1",
        "sha256:0daad5d5e42ee818772b1cee9b2ce7e4"
        "b03286ced99aa252d3b576ffdc8a909d",
    ),
    (
        "STRAT_G1_0022_V1",
        "sha256:20f034d347a6caf6050787b951c7fc6b"
        "f9982fac4fa08b61bd8a84c7a6b40e13",
    ),
)

GENERATION2B_REPLAY_OUTPUT_PATH = Path(
    "results/strategy_research/generation_2b/"
    "trade_level_sizing_replay.json"
)
_CANONICAL_RELATIVE_PATH = Path(
    "strategy_research/generation_2b/"
    "trade_level_sizing_replay.json"
)
_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")


def _require_sha256(value: str, name: str) -> str:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ValueError(f"{name} must be sha256 identity")
    return value


def _require_decimal(value: str, name: str, *, positive: bool) -> Decimal:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be decimal string")
    try:
        result = Decimal(value)
    except Exception as exc:
        raise ValueError(f"{name} must be decimal string") from exc
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    if positive and result <= 0:
        raise ValueError(f"{name} must be positive")
    return result


def _timestamp(value: str, name: str) -> datetime:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str")
    try:
        result = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be ISO-8601 timestamp") from exc
    if (
        result.tzinfo is not None
        or result.second != 0
        or result.microsecond != 0
    ):
        raise ValueError(f"{name} must be naive and minute-aligned")
    return result


def generation2b_replay_decimal_context() -> Context:
    context = Context(
        prec=28,
        rounding=ROUND_HALF_EVEN,
        Emin=-999999,
        Emax=999999,
        capitals=1,
        clamp=0,
    )
    context.traps[InvalidOperation] = True
    context.traps[DivisionByZero] = True
    context.traps[Overflow] = True
    context.traps[Underflow] = False
    context.traps[Subnormal] = False
    context.traps[Inexact] = False
    context.traps[Rounded] = False
    context.traps[Clamped] = False
    context.traps[FloatOperation] = False
    context.clear_flags()
    return context


def _decimal_context_document() -> dict[str, object]:
    return {
        "capitals": 1,
        "clamp": 0,
        "emax": 999999,
        "emin": -999999,
        "flags_clear_scope": "before_each_trade",
        "precision": 28,
        "rounding": "ROUND_HALF_EVEN",
        "traps": {
            "Clamped": False,
            "DivisionByZero": True,
            "FloatOperation": False,
            "Inexact": False,
            "InvalidOperation": True,
            "Overflow": True,
            "Rounded": False,
            "Subnormal": False,
            "Underflow": False,
        },
    }


@dataclass(frozen=True)
class Generation2BTradeLevelSizingReplayAuthority:
    replay_authority_identity: str
    generation2b_execution_manifest_identity: str
    generation2a_normalized_result_identity: str
    generation2b_phase2b_batch_result_identity: str
    generation2b_sizing_evaluator_code_identity: str
    generation2b_semantic_result_identity: str
    generation2b_artifact_identity: str
    generation2b_artifact_sha256: str
    target_risk_fraction: str
    strategy_hypothesis_ids: tuple[str, ...]
    ledger_identities: tuple[tuple[str, str], ...]
    source_row_count: int

    def __post_init__(self) -> None:
        exact = {
            "replay_authority_identity": GENERATION2B_REPLAY_AUTHORITY_IDENTITY,
            "generation2b_execution_manifest_identity": (
                GENERATION2B_EXECUTION_MANIFEST_IDENTITY
            ),
            "generation2a_normalized_result_identity": (
                GENERATION2A_NORMALIZED_RESULT_IDENTITY
            ),
            "generation2b_phase2b_batch_result_identity": (
                GENERATION2B_PHASE2B_BATCH_RESULT_IDENTITY
            ),
            "generation2b_sizing_evaluator_code_identity": (
                GENERATION2B_SIZING_EVALUATOR_CODE_IDENTITY
            ),
            "generation2b_semantic_result_identity": (
                GENERATION2B_SEMANTIC_RESULT_IDENTITY
            ),
            "generation2b_artifact_identity": GENERATION2B_ARTIFACT_IDENTITY,
        }
        for name, expected in exact.items():
            _require_sha256(getattr(self, name), name)
            if getattr(self, name) != expected:
                raise ValueError(f"{name} mismatch")
        if self.generation2b_artifact_sha256 != GENERATION2B_ARTIFACT_SHA256:
            raise ValueError("generation2b_artifact_sha256 mismatch")
        if self.target_risk_fraction != GENERATION2B_REPLAY_TARGET_RISK_FRACTION:
            raise ValueError("target_risk_fraction mismatch")
        if self.strategy_hypothesis_ids != GENERATION2B_REPLAY_STRATEGY_IDS:
            raise ValueError("strategy_hypothesis_ids mismatch")
        if self.ledger_identities != GENERATION2B_REPLAY_LEDGER_IDENTITIES:
            raise ValueError("ledger_identities mismatch")
        if self.source_row_count != GENERATION2B_REPLAY_SOURCE_ROW_COUNT:
            raise ValueError("source_row_count mismatch")


@dataclass(frozen=True)
class Generation2BTradeLevelSizingSourceRow:
    strategy_id: str
    source_ledger_identity: str
    source_row_index: int
    signal_timestamp: str
    entry_timestamp: str
    exit_timestamp: str
    entry_price: str
    atr_at_signal: str
    gross_price_return: str
    gross_barrier_return: str

    def __post_init__(self) -> None:
        if self.strategy_id not in GENERATION2B_REPLAY_STRATEGY_IDS:
            raise ValueError("unknown strategy_id")
        expected = dict(GENERATION2B_REPLAY_LEDGER_IDENTITIES)[self.strategy_id]
        if self.source_ledger_identity != expected:
            raise ValueError("source_ledger_identity mismatch")
        if isinstance(self.source_row_index, bool) or not isinstance(
            self.source_row_index, int
        ) or self.source_row_index < 0:
            raise ValueError("source_row_index must be non-negative integer")
        signal = _timestamp(self.signal_timestamp, "signal_timestamp")
        entry = _timestamp(self.entry_timestamp, "entry_timestamp")
        exit_ = _timestamp(self.exit_timestamp, "exit_timestamp")
        if not signal < entry <= exit_:
            raise ValueError("timestamp ordering mismatch")
        _require_decimal(self.entry_price, "entry_price", positive=True)
        _require_decimal(self.atr_at_signal, "atr_at_signal", positive=True)
        _require_decimal(
            self.gross_price_return,
            "gross_price_return",
            positive=False,
        )
        _require_decimal(
            self.gross_barrier_return,
            "gross_barrier_return",
            positive=False,
        )


@dataclass(frozen=True)
class Generation2BTradeLevelSizingReplayTrade:
    strategy_id: str
    source_ledger_identity: str
    source_row_index: int
    signal_timestamp: str
    entry_timestamp: str
    exit_timestamp: str
    entry_price: str
    atr_at_signal: str
    atr_fraction: str
    position_multiplier: str


@dataclass(frozen=True)
class Generation2BTradeLevelSizingReplayReconciliation:
    strategy_id: str
    trade_count: int
    minimum_position_multiplier: str
    maximum_position_multiplier: str
    mean_position_multiplier: str
    median_position_multiplier: str
    minimum_atr_fraction: str
    maximum_atr_fraction: str
    mean_atr_fraction: str
    median_atr_fraction: str
    reconciled: bool


@dataclass(frozen=True)
class Generation2BTradeLevelSizingReplayResult:
    contract_version: int
    replay_authority_identity: str
    authorized_code_commit: str
    generation2b_execution_manifest_identity: str
    generation2a_normalized_result_identity: str
    generation2b_phase2b_batch_result_identity: str
    generation2b_sizing_evaluator_code_identity: str
    generation2b_semantic_result_identity: str
    generation2b_artifact_identity: str
    generation2b_artifact_sha256: str
    target_risk_fraction: str
    decimal_context: tuple[tuple[str, object], ...]
    strategy_hypothesis_ids: tuple[str, ...]
    ledger_identities: tuple[tuple[str, str], ...]
    trade_count: int
    trades: tuple[Generation2BTradeLevelSizingReplayTrade, ...]
    reconciliation: tuple[
        Generation2BTradeLevelSizingReplayReconciliation, ...
    ]
    semantic_result_identity: str


@dataclass(frozen=True)
class Generation2BTradeLevelSizingReplayPublicationResult:
    output_path: Path
    semantic_result_identity: str
    artifact_identity: str
    published: bool


@dataclass(frozen=True)
class _SizingInput:
    entry_price: Decimal
    atr_at_signal: Decimal


@dataclass(frozen=True)
class _SizingOutput:
    atr_fraction: Decimal
    position_multiplier: Decimal


def evaluate_generation2b_sizing_trade(trade: _SizingInput) -> _SizingOutput:
    """Replay only the canonical Decimal sizing equation."""
    atr_fraction = trade.atr_at_signal / trade.entry_price
    position_multiplier = (
        Decimal(GENERATION2B_REPLAY_TARGET_RISK_FRACTION)
        / atr_fraction
    )
    return _SizingOutput(atr_fraction, position_multiplier)


def _mean(values: tuple[Decimal, ...]) -> Decimal:
    with localcontext(generation2b_replay_decimal_context()):
        return sum(values, Decimal(0)) / Decimal(len(values))


def _median(values: tuple[Decimal, ...]) -> Decimal:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    with localcontext(generation2b_replay_decimal_context()):
        return (ordered[middle - 1] + ordered[middle]) / Decimal(2)


def _observed_reconciliation(
    strategy_id: str,
    trades: tuple[Generation2BTradeLevelSizingReplayTrade, ...],
) -> Generation2BTradeLevelSizingReplayReconciliation:
    multipliers = tuple(Decimal(item.position_multiplier) for item in trades)
    fractions = tuple(Decimal(item.atr_fraction) for item in trades)
    return Generation2BTradeLevelSizingReplayReconciliation(
        strategy_id=strategy_id,
        trade_count=len(trades),
        minimum_position_multiplier=str(min(multipliers)),
        maximum_position_multiplier=str(max(multipliers)),
        mean_position_multiplier=str(_mean(multipliers)),
        median_position_multiplier=str(_median(multipliers)),
        minimum_atr_fraction=str(min(fractions)),
        maximum_atr_fraction=str(max(fractions)),
        mean_atr_fraction=str(_mean(fractions)),
        median_atr_fraction=str(_median(fractions)),
        reconciled=True,
    )


def _trade_document(
    trade: Generation2BTradeLevelSizingReplayTrade,
) -> dict[str, object]:
    return {field.name: getattr(trade, field.name) for field in fields(trade)}


def _reconciliation_equal(
    observed: Generation2BTradeLevelSizingReplayReconciliation,
    expected: Generation2BTradeLevelSizingReplayReconciliation,
) -> bool:
    return all(
        getattr(observed, field.name) == getattr(expected, field.name)
        for field in fields(observed)
    )


def replay_generation2b_trade_level_sizing(
    *,
    authority: Generation2BTradeLevelSizingReplayAuthority,
    authorized_code_commit: str,
    ledgers: Mapping[str, tuple[Generation2BTradeLevelSizingSourceRow, ...]],
    expected_reconciliation: tuple[
        Generation2BTradeLevelSizingReplayReconciliation, ...
    ],
    enforce_production_inventory: bool = True,
) -> Generation2BTradeLevelSizingReplayResult:
    if not isinstance(authority, Generation2BTradeLevelSizingReplayAuthority):
        raise TypeError("authority has wrong type")
    if not isinstance(authorized_code_commit, str) or _COMMIT.fullmatch(
        authorized_code_commit
    ) is None:
        raise ValueError("authorized_code_commit must be git identity")
    if tuple(ledgers) != GENERATION2B_REPLAY_STRATEGY_IDS:
        raise ValueError("ledger family and order mismatch")
    if tuple(item.strategy_id for item in expected_reconciliation) != (
        GENERATION2B_REPLAY_STRATEGY_IDS
    ):
        raise ValueError("reconciliation family and order mismatch")

    replayed: list[Generation2BTradeLevelSizingReplayTrade] = []
    observed_reconciliations = []
    for strategy_id in GENERATION2B_REPLAY_STRATEGY_IDS:
        rows = ledgers[strategy_id]
        if not isinstance(rows, tuple) or not rows:
            raise ValueError("each ledger must be non-empty tuple")
        strategy_trades = []
        for expected_index, row in enumerate(rows):
            if not isinstance(row, Generation2BTradeLevelSizingSourceRow):
                raise TypeError("ledger rows have wrong type")
            if row.strategy_id != strategy_id:
                raise ValueError("row strategy mismatch")
            if row.source_row_index != expected_index:
                raise ValueError("source row order or index mismatch")
            with localcontext(generation2b_replay_decimal_context()):
                result = evaluate_generation2b_sizing_trade(
                    _SizingInput(
                        entry_price=Decimal(row.entry_price),
                        atr_at_signal=Decimal(row.atr_at_signal),
                    )
                )
            trade = Generation2BTradeLevelSizingReplayTrade(
                strategy_id=row.strategy_id,
                source_ledger_identity=row.source_ledger_identity,
                source_row_index=row.source_row_index,
                signal_timestamp=row.signal_timestamp,
                entry_timestamp=row.entry_timestamp,
                exit_timestamp=row.exit_timestamp,
                entry_price=row.entry_price,
                atr_at_signal=row.atr_at_signal,
                atr_fraction=str(result.atr_fraction),
                position_multiplier=str(result.position_multiplier),
            )
            strategy_trades.append(trade)
            replayed.append(trade)
        observed = _observed_reconciliation(
            strategy_id, tuple(strategy_trades)
        )
        expected = expected_reconciliation[
            GENERATION2B_REPLAY_STRATEGY_IDS.index(strategy_id)
        ]
        if not _reconciliation_equal(observed, expected):
            raise ValueError(f"{strategy_id} reconciliation mismatch")
        observed_reconciliations.append(observed)

    if enforce_production_inventory and len(replayed) != authority.source_row_count:
        raise ValueError("production source row count mismatch")

    result = Generation2BTradeLevelSizingReplayResult(
        contract_version=1,
        replay_authority_identity=authority.replay_authority_identity,
        authorized_code_commit=authorized_code_commit,
        generation2b_execution_manifest_identity=(
            authority.generation2b_execution_manifest_identity
        ),
        generation2a_normalized_result_identity=(
            authority.generation2a_normalized_result_identity
        ),
        generation2b_phase2b_batch_result_identity=(
            authority.generation2b_phase2b_batch_result_identity
        ),
        generation2b_sizing_evaluator_code_identity=(
            authority.generation2b_sizing_evaluator_code_identity
        ),
        generation2b_semantic_result_identity=(
            authority.generation2b_semantic_result_identity
        ),
        generation2b_artifact_identity=authority.generation2b_artifact_identity,
        generation2b_artifact_sha256=authority.generation2b_artifact_sha256,
        target_risk_fraction=authority.target_risk_fraction,
        decimal_context=tuple(_decimal_context_document().items()),
        strategy_hypothesis_ids=authority.strategy_hypothesis_ids,
        ledger_identities=authority.ledger_identities,
        trade_count=len(replayed),
        trades=tuple(replayed),
        reconciliation=tuple(observed_reconciliations),
        semantic_result_identity="sha256:" + "0" * 64,
    )
    identity = compute_generation2b_trade_level_sizing_replay_identity(result)
    return replace(result, semantic_result_identity=identity)


def generation2b_trade_level_sizing_replay_preimage(
    result: Generation2BTradeLevelSizingReplayResult,
) -> dict[str, object]:
    if not isinstance(result, Generation2BTradeLevelSizingReplayResult):
        raise TypeError("result has wrong type")
    return {
        "contract_version": result.contract_version,
        "replay_authority_identity": result.replay_authority_identity,
        "authorized_code_commit": result.authorized_code_commit,
        "generation2b_execution_manifest_identity": (
            result.generation2b_execution_manifest_identity
        ),
        "generation2a_normalized_result_identity": (
            result.generation2a_normalized_result_identity
        ),
        "generation2b_phase2b_batch_result_identity": (
            result.generation2b_phase2b_batch_result_identity
        ),
        "generation2b_sizing_evaluator_code_identity": (
            result.generation2b_sizing_evaluator_code_identity
        ),
        "generation2b_semantic_result_identity": (
            result.generation2b_semantic_result_identity
        ),
        "generation2b_artifact_identity": result.generation2b_artifact_identity,
        "generation2b_artifact_sha256": result.generation2b_artifact_sha256,
        "target_risk_fraction": result.target_risk_fraction,
        "decimal_context": dict(result.decimal_context),
        "strategy_hypothesis_ids": list(result.strategy_hypothesis_ids),
        "ledger_identities": [
            {"strategy_id": strategy_id, "ledger_identity": identity}
            for strategy_id, identity in result.ledger_identities
        ],
        "trade_count": result.trade_count,
        "trades": [_trade_document(item) for item in result.trades],
    }


def compute_generation2b_trade_level_sizing_replay_identity(
    result: Generation2BTradeLevelSizingReplayResult,
) -> str:
    payload = json.dumps(
        generation2b_trade_level_sizing_replay_preimage(result),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def serialize_generation2b_trade_level_sizing_replay(
    result: Generation2BTradeLevelSizingReplayResult,
) -> bytes:
    recomputed = compute_generation2b_trade_level_sizing_replay_identity(result)
    if result.semantic_result_identity != recomputed:
        raise ValueError("semantic result identity mismatch")
    document = generation2b_trade_level_sizing_replay_preimage(result)
    document["semantic_result_identity"] = result.semantic_result_identity
    return (
        json.dumps(
            document,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        + b"\n"
    )


def compute_generation2b_trade_level_sizing_replay_artifact_identity(
    serialized_bytes: bytes,
) -> str:
    if not isinstance(serialized_bytes, bytes):
        raise TypeError("serialized_bytes must be bytes")
    return "sha256:" + hashlib.sha256(serialized_bytes).hexdigest()


def _existing_identical(destination: Path, payload: bytes) -> bool:
    if not destination.exists():
        return False
    if destination.read_bytes() == payload:
        return True
    raise FileExistsError("replay destination contains different bytes")


def _fsync_directory(path: Path) -> None:
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        try:
            os.fsync(fd)
        except OSError:
            pass
    finally:
        os.close(fd)


def publish_generation2b_trade_level_sizing_replay(
    result: Generation2BTradeLevelSizingReplayResult,
    *,
    results_root: Path = Path("results"),
) -> Generation2BTradeLevelSizingReplayPublicationResult:
    if not isinstance(results_root, Path):
        raise TypeError("results_root must be Path")
    payload = serialize_generation2b_trade_level_sizing_replay(result)
    artifact_identity = (
        compute_generation2b_trade_level_sizing_replay_artifact_identity(
            payload
        )
    )
    destination = results_root / _CANONICAL_RELATIVE_PATH
    if _existing_identical(destination, payload):
        return Generation2BTradeLevelSizingReplayPublicationResult(
            output_path=destination,
            semantic_result_identity=result.semantic_result_identity,
            artifact_identity=artifact_identity,
            published=False,
        )

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    published = False
    try:
        fd, raw_path = tempfile.mkstemp(
            prefix=".trade_level_sizing_replay.",
            suffix=".tmp",
            dir=destination.parent,
        )
        temporary_path = Path(raw_path)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
        except BaseException:
            try:
                os.close(fd)
            except OSError:
                pass
            raise
        try:
            os.link(temporary_path, destination)
            published = True
        except FileExistsError:
            _existing_identical(destination, payload)
        if destination.read_bytes() != payload:
            raise ValueError("published replay bytes mismatch")
        _fsync_directory(destination.parent)
        return Generation2BTradeLevelSizingReplayPublicationResult(
            output_path=destination,
            semantic_result_identity=result.semantic_result_identity,
            artifact_identity=artifact_identity,
            published=published,
        )
    finally:
        if temporary_path is not None and temporary_path.exists():
            try:
                temporary_path.unlink()
            except OSError:
                pass
