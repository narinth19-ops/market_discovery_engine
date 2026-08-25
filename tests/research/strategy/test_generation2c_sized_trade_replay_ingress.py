from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import datetime
from decimal import Decimal
import hashlib
from pathlib import Path

import pytest


REPLAY_PATH = Path(
    "results/strategy_research/generation_2b/"
    "trade_level_sizing_replay.json"
)
G2B_PATH = Path(
    "results/strategy_research/generation_2b/"
    "corrected_execution_result.json"
)
G2C_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)

REPLAY_SHA256 = (
    "863ebbe8cf601bcca232075cd278f8888"
    "dfe38c748529fe7382ba959ca68f523"
)
REPLAY_ARTIFACT_IDENTITY = "sha256:" + REPLAY_SHA256
REPLAY_SEMANTIC_IDENTITY = (
    "sha256:8850434c5a2d6aa21f91e53b60181c0"
    "2527566cdd1b75b49ccf69b052171a182"
)
REPLAY_AUTHORITY_IDENTITY = (
    "sha256:0da17b25695ea103e578d2678762297d"
    "f9bc34a4c082ad7155490008da61ac6f"
)
G2B_SHA256 = (
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)
G2B_ARTIFACT_IDENTITY = "sha256:" + G2B_SHA256
G2B_SEMANTIC_IDENTITY = (
    "sha256:4afa59595084a5cf4065dcb38e4216f"
    "bd5916cb507a52ec3186bae403dad7393"
)
TRADE_COUNT = 584_914
STRATEGY_IDS = (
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
TRADE_FIELDS = frozenset(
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


def _module():
    from src.research.strategy import (
        generation2c_sized_trade_replay_ingress,
    )

    return generation2c_sized_trade_replay_ingress


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def test_ingress_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2CSizedTradeReplayIngressResult",
    )
    assert hasattr(
        module,
        "ingest_generation2c_sized_trade_replay",
    )


def test_frozen_paths_and_authorities_are_exact() -> None:
    module = _module()

    assert module.GENERATION2C_REPLAY_PATH == REPLAY_PATH
    assert module.GENERATION2C_HISTORICAL_G2B_PATH == G2B_PATH
    assert module.GENERATION2C_REPLAY_SHA256 == REPLAY_SHA256
    assert (
        module.GENERATION2C_REPLAY_ARTIFACT_IDENTITY
        == REPLAY_ARTIFACT_IDENTITY
    )
    assert (
        module.GENERATION2C_REPLAY_SEMANTIC_IDENTITY
        == REPLAY_SEMANTIC_IDENTITY
    )
    assert (
        module.GENERATION2C_REPLAY_AUTHORITY_IDENTITY
        == REPLAY_AUTHORITY_IDENTITY
    )
    assert module.GENERATION2C_HISTORICAL_G2B_SHA256 == G2B_SHA256
    assert (
        module.GENERATION2C_HISTORICAL_G2B_ARTIFACT_IDENTITY
        == G2B_ARTIFACT_IDENTITY
    )
    assert (
        module.GENERATION2C_HISTORICAL_G2B_SEMANTIC_IDENTITY
        == G2B_SEMANTIC_IDENTITY
    )


def test_frozen_inventory_and_trade_structure_are_exact() -> None:
    module = _module()

    assert module.GENERATION2C_REPLAY_TRADE_COUNT == TRADE_COUNT
    assert module.GENERATION2C_STRATEGY_IDS == STRATEGY_IDS
    assert module.GENERATION2C_REPLAY_TRADE_FIELDS == TRADE_FIELDS


def test_ingress_translates_the_frozen_replay_exactly() -> None:
    module = _module()

    result = module.ingest_generation2c_sized_trade_replay()

    assert result.replay_semantic_identity == REPLAY_SEMANTIC_IDENTITY
    assert result.replay_artifact_identity == REPLAY_ARTIFACT_IDENTITY
    assert result.trade_count == TRADE_COUNT
    assert isinstance(result.trades, tuple)
    assert len(result.trades) == TRADE_COUNT

    first = result.trades[0]
    assert first.strategy_id == "STRAT_G1_0001_V1"
    assert first.signal_timestamp == datetime(2016, 1, 4, 3, 31)
    assert first.entry_timestamp == datetime(2016, 1, 4, 3, 32)
    assert first.exit_timestamp == datetime(2016, 1, 4, 3, 33)
    assert first.position_multiplier == Decimal(
        "2.281128983307834660115086795"
    )

    last = result.trades[-1]
    assert last.strategy_id == "STRAT_G1_0022_V1"
    assert last.signal_timestamp == datetime(2026, 6, 26, 16, 56)
    assert last.entry_timestamp == datetime(2026, 6, 26, 16, 57)
    assert last.exit_timestamp == datetime(2026, 6, 26, 16, 57)
    assert last.position_multiplier == Decimal(
        "1.757427193709870053107417927"
    )


def test_ingress_result_is_immutable() -> None:
    module = _module()
    result = module.ingest_generation2c_sized_trade_replay()

    with pytest.raises(FrozenInstanceError):
        result.trade_count = 0


def test_repeated_ingress_is_deterministic() -> None:
    module = _module()

    first = module.ingest_generation2c_sized_trade_replay()
    second = module.ingest_generation2c_sized_trade_replay()

    assert second == first


def test_authority_is_verified_before_any_trade_materialization(
    monkeypatch,
) -> None:
    module = _module()
    materialized = False

    def forbidden_translation(*args, **kwargs):
        nonlocal materialized
        materialized = True
        raise AssertionError("translation must not begin")

    monkeypatch.setattr(
        module,
        "_translate_replay_trade",
        forbidden_translation,
    )
    monkeypatch.setattr(
        module,
        "GENERATION2C_REPLAY_SHA256",
        "0" * 64,
    )

    with pytest.raises(ValueError):
        module.ingest_generation2c_sized_trade_replay()

    assert materialized is False


def test_ingress_does_not_call_generation2b_sizing_recomputation(
    monkeypatch,
) -> None:
    module = _module()
    from src.research.strategy import (
        generation2b_trade_level_sizing_replay,
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("Generation-2C must not recompute sizing")

    monkeypatch.setattr(
        generation2b_trade_level_sizing_replay,
        "evaluate_generation2b_sizing_trade",
        forbidden,
    )
    monkeypatch.setattr(
        generation2b_trade_level_sizing_replay,
        "replay_generation2b_trade_level_sizing",
        forbidden,
    )

    result = module.ingest_generation2c_sized_trade_replay()

    assert result.trade_count == TRADE_COUNT


def test_ingress_preserves_duplicate_rows_and_replay_order() -> None:
    module = _module()

    assert hasattr(module, "_translate_verified_replay_trades")

    duplicate = {
        "strategy_id": STRATEGY_IDS[0],
        "source_ledger_identity": "sha256:" + "a" * 64,
        "source_row_index": 0,
        "signal_timestamp": "2020-01-01T00:00:00",
        "entry_timestamp": "2020-01-01T00:01:00",
        "exit_timestamp": "2020-01-01T00:02:00",
        "entry_price": "100",
        "atr_at_signal": "2",
        "atr_fraction": "0.02",
        "position_multiplier": "0.0500",
    }
    later = dict(
        duplicate,
        source_row_index=1,
        signal_timestamp="2019-01-01T00:00:00",
        entry_timestamp="2019-01-01T00:01:00",
        exit_timestamp="2019-01-01T00:02:00",
        position_multiplier="3.1415900",
    )

    trades = module._translate_verified_replay_trades(
        (duplicate, duplicate.copy(), later)
    )

    assert len(trades) == 3
    assert trades[0] == trades[1]
    assert trades[2].entry_timestamp.year == 2019
    assert trades[0].position_multiplier.as_tuple().exponent == -4
    assert trades[2].position_multiplier.as_tuple().exponent == -7


@pytest.mark.parametrize(
    "field,value",
    [
        ("signal_timestamp", "2020-01-01T00:00:00Z"),
        ("entry_timestamp", "2020-01-01 00:01:00"),
        ("exit_timestamp", "not-a-timestamp"),
        ("signal_timestamp", "2020-01-01T00:01:00"),
        ("entry_timestamp", "2020-01-01T00:03:00"),
    ],
)
def test_translation_rejects_invalid_timestamp_semantics(
    field: str,
    value: str,
) -> None:
    module = _module()
    row = {
        "strategy_id": STRATEGY_IDS[0],
        "source_ledger_identity": "sha256:" + "a" * 64,
        "source_row_index": 0,
        "signal_timestamp": "2020-01-01T00:00:00",
        "entry_timestamp": "2020-01-01T00:01:00",
        "exit_timestamp": "2020-01-01T00:02:00",
        "entry_price": "100",
        "atr_at_signal": "2",
        "atr_fraction": "0.02",
        "position_multiplier": "0.05",
    }
    row[field] = value

    with pytest.raises(ValueError):
        module._translate_verified_replay_trades((row,))


def test_authority_artifacts_and_destination_remain_unchanged() -> None:
    assert _sha256(REPLAY_PATH) == REPLAY_SHA256
    assert _sha256(G2B_PATH) == G2B_SHA256
    assert not G2C_PATH.exists()
