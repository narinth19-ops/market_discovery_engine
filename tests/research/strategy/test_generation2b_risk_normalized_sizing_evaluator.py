from __future__ import annotations

from decimal import Decimal

import pytest


def _module():
    from src.research.strategy import (
        generation2b_risk_normalized_sizing_evaluator,
    )

    return generation2b_risk_normalized_sizing_evaluator


def test_generation2b_sizing_evaluator_exists() -> None:
    module = _module()

    assert hasattr(module, "Generation2BSizingTrade")
    assert hasattr(module, "Generation2BSizedTrade")
    assert hasattr(module, "evaluate_generation2b_sizing_trade")


def test_target_risk_fraction_is_frozen() -> None:
    module = _module()

    assert module.TARGET_RISK_FRACTION == Decimal("0.001")


def test_atr_fraction_is_atr_divided_by_entry_price() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0.0015"),
        gross_barrier_return=Decimal("0.3"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    assert result.atr_fraction == Decimal("0.005")


def test_position_multiplier_is_target_risk_over_atr_fraction() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0.0015"),
        gross_barrier_return=Decimal("0.3"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    assert result.position_multiplier == Decimal("0.2")


def test_sized_return_uses_normalized_path_as_primary_authority() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("1073.76"),
        atr_at_signal=Decimal("0.4707142857143286"),
        gross_price_return=Decimal("0.00043837941971613167"),
        gross_barrier_return=Decimal("1.000000000000138"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    expected = (
        trade.gross_barrier_return
        * module.TARGET_RISK_FRACTION
    )

    assert result.gross_sized_return == expected


def test_sized_return_reconciles_from_normalized_path() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0.0015"),
        gross_barrier_return=Decimal("0.3"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    assert result.gross_sized_return == (
        trade.gross_barrier_return
        * module.TARGET_RISK_FRACTION
    )


def test_inconsistent_raw_and_normalized_returns_fail_closed() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0.001"),
        gross_barrier_return=Decimal("0.3"),
    )

    with pytest.raises(ValueError):
        module.evaluate_generation2b_sizing_trade(trade)


@pytest.mark.parametrize(
    ("entry_price", "atr_at_signal"),
    [
        ("0", "10"),
        ("-1", "10"),
        ("2000", "0"),
        ("2000", "-1"),
    ],
)
def test_nonpositive_price_or_atr_fails_closed(
    entry_price: str,
    atr_at_signal: str,
) -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.Generation2BSizingTrade(
            entry_price=Decimal(entry_price),
            atr_at_signal=Decimal(atr_at_signal),
            gross_price_return=Decimal("0"),
            gross_barrier_return=Decimal("0"),
        )


def test_nonfinite_values_fail_closed() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.Generation2BSizingTrade(
            entry_price=Decimal("2000"),
            atr_at_signal=Decimal("10"),
            gross_price_return=Decimal("NaN"),
            gross_barrier_return=Decimal("0"),
        )


def test_primary_sizing_does_not_cap_multiplier() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("0.01"),
        gross_price_return=Decimal("0.000005"),
        gross_barrier_return=Decimal("1"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    assert result.position_multiplier == Decimal("200")
    assert result.gross_sized_return == Decimal("0.001")


def test_sized_trade_is_immutable() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0.0015"),
        gross_barrier_return=Decimal("0.3"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    with pytest.raises(Exception):
        result.position_multiplier = Decimal("1")

def test_binary64_reconciliation_bound_is_frozen_gamma6() -> None:
    module = _module()

    u = Decimal(2) ** Decimal(-53)
    expected = (
        Decimal(6) * u
        / (Decimal(1) - Decimal(6) * u)
    )

    assert (
        module.GENERATION2B_BINARY64_RECONCILIATION_BOUND
        == expected
    )


def test_binary64_residual_within_gamma6_is_accepted() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("1073.76"),
        atr_at_signal=Decimal("0.4707142857143286"),
        gross_price_return=Decimal("0.00043837941971613167"),
        gross_barrier_return=Decimal("1.000000000000138"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    assert result.reconciliation_passed is True
    assert result.reconciliation_relative_residual >= Decimal(0)
    assert (
        result.reconciliation_relative_residual
        <= module.GENERATION2B_BINARY64_RECONCILIATION_BOUND
    )


def test_binary64_reconciliation_residual_is_exposed() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("1073.76"),
        atr_at_signal=Decimal("0.4707142857143286"),
        gross_price_return=Decimal("0.00043837941971613167"),
        gross_barrier_return=Decimal("1.000000000000138"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    assert isinstance(
        result.reconciliation_relative_residual,
        Decimal,
    )
    assert result.reconciliation_relative_residual.is_finite()


def test_zero_zero_binary64_paths_reconcile() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0"),
        gross_barrier_return=Decimal("0"),
    )

    result = module.evaluate_generation2b_sizing_trade(trade)

    assert result.gross_sized_return == Decimal("0")
    assert result.reconciliation_relative_residual == Decimal("0")
    assert result.reconciliation_passed is True


def test_exactly_one_zero_binary64_path_fails_closed() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0"),
        gross_barrier_return=Decimal("0.3"),
    )

    with pytest.raises(
        ValueError,
        match="numerical reconciliation",
    ):
        module.evaluate_generation2b_sizing_trade(trade)


def test_opposite_sign_binary64_paths_fail_closed() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("-0.0015"),
        gross_barrier_return=Decimal("0.3"),
    )

    with pytest.raises(
        ValueError,
        match="numerical reconciliation",
    ):
        module.evaluate_generation2b_sizing_trade(trade)


def test_materially_inconsistent_paths_still_fail_closed() -> None:
    module = _module()

    trade = module.Generation2BSizingTrade(
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0.001"),
        gross_barrier_return=Decimal("0.3"),
    )

    with pytest.raises(
        ValueError,
        match="numerical reconciliation",
    ):
        module.evaluate_generation2b_sizing_trade(trade)
