import pytest

from src.research.strategy import (
    generation2c_portfolio_feasibility_evaluator as module,
)


EXPECTED_GENERATION2C_STRATEGY_IDS = (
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


def test_generation2c_freezes_exact_strategy_family() -> None:
    assert module.GENERATION2C_STRATEGY_IDS == (
        EXPECTED_GENERATION2C_STRATEGY_IDS
    )


def test_generation2c_family_preserves_exact_order() -> None:
    assert tuple(module.GENERATION2C_STRATEGY_IDS) == (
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


def test_generation2c_exposure_trade_rejects_unknown_strategy() -> None:
    with pytest.raises(
        ValueError,
        match="unknown Generation-2C strategy id",
    ):
        module.ExposureTrade(
            strategy_id="UNKNOWN",
            entry_timestamp=__import__("datetime").datetime(
                2025, 1, 1, 10, 0
            ),
            exit_timestamp=__import__("datetime").datetime(
                2025, 1, 1, 10, 1
            ),
            position_multiplier=__import__("decimal").Decimal("1"),
        )
