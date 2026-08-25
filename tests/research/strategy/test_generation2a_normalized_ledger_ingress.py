from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest


def _module():
    from src.research.strategy import generation2a_normalized_ledger_ingress

    return generation2a_normalized_ledger_ingress


def test_generation2a_ledger_ingress_exists() -> None:
    module = _module()

    assert hasattr(module, "Generation2ALedgerAuthority")
    assert hasattr(module, "Generation2ALedgerRow")
    assert hasattr(module, "load_generation2a_ledger")


def test_generation2a_authority_requires_exact_nine_strategy_family() -> None:
    module = _module()

    identities = {
        f"STRAT_G1_{i:04d}_V1": "sha256:" + "a" * 64
        for i in range(9)
    }

    with pytest.raises(ValueError):
        module.Generation2ALedgerAuthority(
            phase2b_batch_result_identity="sha256:" + "b" * 64,
            ledger_identities=identities,
        )


def test_generation2a_authority_requires_sha256_batch_identity() -> None:
    module = _module()

    identities = {
        sid: "sha256:" + "a" * 64
        for sid in module.GENERATION2A_STRATEGY_IDS
    }

    with pytest.raises(ValueError):
        module.Generation2ALedgerAuthority(
            phase2b_batch_result_identity="bad",
            ledger_identities=identities,
        )


def test_generation2a_authority_requires_sha256_ledger_identities() -> None:
    module = _module()

    identities = {
        sid: "sha256:" + "a" * 64
        for sid in module.GENERATION2A_STRATEGY_IDS
    }
    identities[module.GENERATION2A_STRATEGY_IDS[0]] = ""

    with pytest.raises(ValueError):
        module.Generation2ALedgerAuthority(
            phase2b_batch_result_identity="sha256:" + "b" * 64,
            ledger_identities=identities,
        )


def test_generation2a_ledger_row_preserves_both_return_spaces() -> None:
    module = _module()

    row = module.Generation2ALedgerRow(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        signal_timestamp="2020-01-01T00:00:00",
        entry_timestamp="2020-01-01T00:01:00",
        exit_timestamp="2020-01-01T00:02:00",
        entry_price=Decimal("1500"),
        atr_at_signal=Decimal("1.5"),
        gross_price_return=Decimal("0.001"),
        gross_barrier_return=Decimal("1"),
        exit_reason="TAKE_PROFIT",
        holding_bars=2,
        same_bar_collision_flag=False,
        gap_flag=False,
        cost_mode="GROSS_ONLY",
    )

    assert row.gross_price_return == Decimal("0.001")
    assert row.gross_barrier_return == Decimal("1")


def test_generation2a_ledger_row_requires_gross_only() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.Generation2ALedgerRow(
            strategy_hypothesis_id="STRAT_G1_0001_V1",
            signal_timestamp="2020-01-01T00:00:00",
            entry_timestamp="2020-01-01T00:01:00",
            exit_timestamp="2020-01-01T00:02:00",
            entry_price=Decimal("1500"),
            atr_at_signal=Decimal("1.5"),
            gross_price_return=Decimal("0.001"),
            gross_barrier_return=Decimal("1"),
            exit_reason="TAKE_PROFIT",
            holding_bars=2,
            same_bar_collision_flag=False,
            gap_flag=False,
            cost_mode="NET",
        )


def test_generation2a_ledger_row_requires_finite_returns() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.Generation2ALedgerRow(
            strategy_hypothesis_id="STRAT_G1_0001_V1",
            signal_timestamp="2020-01-01T00:00:00",
            entry_timestamp="2020-01-01T00:01:00",
            exit_timestamp="2020-01-01T00:02:00",
            entry_price=Decimal("1500"),
            atr_at_signal=Decimal("1.5"),
            gross_price_return=Decimal("NaN"),
            gross_barrier_return=Decimal("1"),
            exit_reason="TAKE_PROFIT",
            holding_bars=2,
            same_bar_collision_flag=False,
            gap_flag=False,
            cost_mode="GROSS_ONLY",
        )


def test_generation2a_loader_verifies_identity_before_parse(
    tmp_path: Path,
) -> None:
    module = _module()

    path = tmp_path / "STRAT_G1_0001_V1.csv"
    path.write_text("definitely,not,the,canonical,ledger\n")

    with pytest.raises(ValueError, match="ledger identity mismatch"):
        module.load_generation2a_ledger(
            path=path,
            strategy_id="STRAT_G1_0001_V1",
            expected_identity="sha256:" + "0" * 64,
        )


def test_generation2a_loader_requires_exact_corrected_schema(
    tmp_path: Path,
) -> None:
    module = _module()

    path = tmp_path / "STRAT_G1_0001_V1.csv"
    path.write_text(
        "strategy_hypothesis_id,gross_barrier_return\n"
        "STRAT_G1_0001_V1,1\n"
    )

    identity = module.compute_file_identity(path)

    with pytest.raises(ValueError, match="ledger schema mismatch"):
        module.load_generation2a_ledger(
            path=path,
            strategy_id="STRAT_G1_0001_V1",
            expected_identity=identity,
        )


def test_generation2a_loader_rejects_wrong_strategy_rows(
    tmp_path: Path,
) -> None:
    module = _module()

    header = ",".join(module.CORRECTED_PHASE2B_LEDGER_SCHEMA)
    values = {
        name: ""
        for name in module.CORRECTED_PHASE2B_LEDGER_SCHEMA
    }

    values.update(
        {
            "strategy_hypothesis_identity": "sha256:" + "a" * 64,
            "strategy_hypothesis_id": "STRAT_G1_9999_V1",
            "source_edge_id": "EDGE_G1_0001",
            "source_candidate_identity": "sha256:" + "b" * 64,
            "execution_contract_identity": "sha256:" + "c" * 64,
            "signal_timestamp": "2020-01-01T00:00:00",
            "entry_timestamp": "2020-01-01T00:01:00",
            "exit_timestamp": "2020-01-01T00:02:00",
            "entry_price": "1500",
            "exit_price": "1498.5",
            "atr_at_signal": "1.5",
            "take_profit": "1498.5",
            "stop_loss": "1501.5",
            "trade_direction": "-1",
            "holding_bars": "2",
            "exit_reason": "TAKE_PROFIT",
            "same_bar_collision_flag": "False",
            "gap_flag": "False",
            "gross_price_return": "0.001",
            "gross_barrier_return": "1",
            "cost_mode": "GROSS_ONLY",
        }
    )

    path = tmp_path / "STRAT_G1_0001_V1.csv"
    path.write_text(
        header + "\n"
        + ",".join(
            values[name]
            for name in module.CORRECTED_PHASE2B_LEDGER_SCHEMA
        )
        + "\n"
    )

    identity = module.compute_file_identity(path)

    with pytest.raises(ValueError, match="strategy identity mismatch"):
        module.load_generation2a_ledger(
            path=path,
            strategy_id="STRAT_G1_0001_V1",
            expected_identity=identity,
        )
