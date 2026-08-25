from __future__ import annotations

from dataclasses import FrozenInstanceError
from decimal import Decimal

import pytest

from src.research.strategy.generation2a_normalized_ledger_ingress import (
    Generation2ALedgerRow,
)


def _module():
    from src.research.strategy import (
        generation2b_risk_normalized_robustness_projection,
    )

    return generation2b_risk_normalized_robustness_projection


def _row(
    *,
    strategy_id: str = "STRAT_G1_0001_V1",
    year: int = 2016,
    gross_barrier_return: str = "1",
) -> Generation2ALedgerRow:
    barrier = Decimal(gross_barrier_return)
    entry = Decimal("2000")
    atr = Decimal("10")

    return Generation2ALedgerRow(
        strategy_hypothesis_id=strategy_id,
        signal_timestamp=f"{year}-01-01T00:00:00",
        entry_timestamp=f"{year}-01-01T00:01:00",
        exit_timestamp=f"{year}-01-01T00:02:00",
        entry_price=entry,
        atr_at_signal=atr,
        gross_price_return=(
            barrier * atr / entry
        ),
        gross_barrier_return=barrier,
        exit_reason="TAKE_PROFIT",
        holding_bars=1,
        same_bar_collision_flag=False,
        gap_flag=False,
        cost_mode="GROSS_ONLY",
    )


def test_projection_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2BRobustnessProjection",
    )
    assert hasattr(
        module,
        "project_generation2b_robustness",
    )


def test_projection_uses_gross_sized_return_space() -> None:
    module = _module()

    result = module.project_generation2b_robustness(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        rows=(
            _row(gross_barrier_return="1"),
            _row(gross_barrier_return="-0.25"),
        ),
    )

    assert result.gross_sized_cumulative == Decimal("0.00075")
    assert result.gross_sized_mean == Decimal("0.000375")


def test_projection_reports_temporal_structure() -> None:
    module = _module()

    rows = tuple(
        _row(
            year=year,
            gross_barrier_return="1",
        )
        for year in range(2016, 2027)
    )

    result = module.project_generation2b_robustness(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        rows=rows,
    )

    assert result.active_year_count == 11
    assert result.positive_year_count == 11
    assert result.negative_year_count == 0
    assert result.early > 0
    assert result.middle > 0
    assert result.late > 0
    assert result.second_half > 0
    assert result.nonpositive_rolling_window_count == 0
    assert result.rolling_window_count == 9


def test_projection_reports_concentration() -> None:
    module = _module()

    rows = tuple(
        _row(
            gross_barrier_return=str(value),
        )
        for value in range(1, 101)
    )

    result = module.project_generation2b_robustness(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        rows=rows,
    )

    assert result.top_one_percent_count == 1
    assert result.top_one_percent_contribution > 0
    assert (
        result.cumulative_excluding_top_one_percent
        < result.gross_sized_cumulative
    )


def test_projection_classification_is_observed_not_supplied() -> None:
    module = _module()

    rows = tuple(
        _row(
            year=year,
            gross_barrier_return="1",
        )
        for year in range(2016, 2027)
        for _ in range(3)
    )

    result = module.project_generation2b_robustness(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        rows=rows,
    )

    assert result.trade_count == 33
    assert result.active_year_count == 11
    assert result.classification == "N1"


def test_projection_rejects_wrong_strategy_rows() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.project_generation2b_robustness(
            strategy_hypothesis_id="STRAT_G1_0001_V1",
            rows=(
                _row(
                    strategy_id="STRAT_G1_0002_V1",
                ),
            ),
        )


def test_projection_is_immutable() -> None:
    module = _module()

    result = module.project_generation2b_robustness(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        rows=(
            _row(),
        ),
    )

    with pytest.raises(
        (FrozenInstanceError, AttributeError),
    ):
        result.classification = "N5"
