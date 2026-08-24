from __future__ import annotations

from src.research.strategy.execution_contract import (
    StrategyExecutionContract,
    compute_strategy_execution_contract_identity,
    fixed_generation1_execution_contract,
)


def test_fixed_contract_identity_recomputes_from_all_material_semantics() -> None:
    contract = fixed_generation1_execution_contract()
    assert contract.contract_identity == compute_strategy_execution_contract_identity(
        contract_version=contract.contract_version,
        direction=contract.direction,
        entry_timing=contract.entry_timing,
        atr_authority=contract.atr_authority,
        take_profit_atr_multiple=contract.take_profit_atr_multiple,
        stop_loss_atr_multiple=contract.stop_loss_atr_multiple,
        timeout_bars=contract.timeout_bars,
        repeated_signal_policy=contract.repeated_signal_policy,
        collision_policy=contract.collision_policy,
        gap_policy=contract.gap_policy,
        return_convention=contract.return_convention,
        cost_accounting=contract.cost_accounting,
    )


def test_every_material_rule_changes_contract_identity() -> None:
    contract = fixed_generation1_execution_contract()
    changes = {
        "contract_version": 2,
        "direction": 1,
        "entry_timing": "SAME_BAR_CLOSE",
        "atr_authority": "ENTRY_BAR_ATR",
        "take_profit_atr_multiple": 2.0,
        "stop_loss_atr_multiple": 2.0,
        "timeout_bars": 11,
        "repeated_signal_policy": "PYRAMID",
        "collision_policy": "TAKE_PROFIT_FIRST",
        "gap_policy": "FILL_AT_BARRIER",
        "return_convention": "UNSIGNED",
        "cost_accounting": "GROSS_ONLY",
    }
    for field, value in changes.items():
        altered = {
            "contract_version": contract.contract_version,
            "direction": contract.direction,
            "entry_timing": contract.entry_timing,
            "atr_authority": contract.atr_authority,
            "take_profit_atr_multiple": contract.take_profit_atr_multiple,
            "stop_loss_atr_multiple": contract.stop_loss_atr_multiple,
            "timeout_bars": contract.timeout_bars,
            "repeated_signal_policy": contract.repeated_signal_policy,
            "collision_policy": contract.collision_policy,
            "gap_policy": contract.gap_policy,
            "return_convention": contract.return_convention,
            "cost_accounting": contract.cost_accounting,
        }
        altered[field] = value
        observed = compute_strategy_execution_contract_identity(
            **altered,
        )
        assert observed != contract.contract_identity, field


def test_contract_rejects_stale_identity() -> None:
    contract = fixed_generation1_execution_contract()
    try:
        StrategyExecutionContract(
            contract_version=contract.contract_version,
            direction=contract.direction,
            entry_timing=contract.entry_timing,
            atr_authority=contract.atr_authority,
            take_profit_atr_multiple=contract.take_profit_atr_multiple,
            stop_loss_atr_multiple=contract.stop_loss_atr_multiple,
            timeout_bars=contract.timeout_bars + 1,
            repeated_signal_policy=contract.repeated_signal_policy,
            collision_policy=contract.collision_policy,
            gap_policy=contract.gap_policy,
            return_convention=contract.return_convention,
            cost_accounting=contract.cost_accounting,
            contract_identity=contract.contract_identity,
        )
    except ValueError as error:
        assert "contract_identity" in str(error)
    else:
        raise AssertionError("stale identity was accepted")
