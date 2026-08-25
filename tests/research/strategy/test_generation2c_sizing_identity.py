from decimal import Decimal

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    verify_position_multiplier_identity,
)


def test_position_multiplier_reconciles_exactly_with_frozen_target_risk():
    assert verify_position_multiplier_identity(
        atr_fraction=Decimal("0.0002"),
        position_multiplier=Decimal("5"),
        target_risk_fraction=Decimal("0.001"),
    ) is True


def test_position_multiplier_mismatch_is_rejected():
    with pytest.raises(ValueError, match="position multiplier identity mismatch"):
        verify_position_multiplier_identity(
            atr_fraction=Decimal("0.0002"),
            position_multiplier=Decimal("4"),
            target_risk_fraction=Decimal("0.001"),
        )


def test_zero_atr_fraction_is_rejected():
    with pytest.raises(ValueError, match="atr fraction must be positive"):
        verify_position_multiplier_identity(
            atr_fraction=Decimal("0"),
            position_multiplier=Decimal("1"),
            target_risk_fraction=Decimal("0.001"),
        )
