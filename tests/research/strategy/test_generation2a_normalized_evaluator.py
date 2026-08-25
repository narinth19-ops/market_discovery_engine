from __future__ import annotations

from datetime import datetime
from decimal import Decimal

import pytest


def _module():
    from src.research.strategy import generation2a_normalized_evaluator

    return generation2a_normalized_evaluator


def test_generation2a_normalized_evaluator_exists() -> None:
    module = _module()

    assert hasattr(module, "NormalizedTrade")
    assert hasattr(module, "NormalizedEvidence")
    assert hasattr(module, "evaluate_normalized_temporal")
    assert hasattr(module, "evaluate_normalized_concentration")
    assert hasattr(module, "classify_normalized_robustness")


def test_normalized_trade_requires_finite_normalized_return() -> None:
    module = _module()

    trade = module.NormalizedTrade(
        signal_timestamp=datetime(2020, 1, 1, 0, 0),
        entry_timestamp=datetime(2020, 1, 1, 0, 1),
        exit_timestamp=datetime(2020, 1, 1, 0, 2),
        normalized_return=Decimal("1"),
    )

    assert trade.normalized_return == Decimal("1")

    with pytest.raises(ValueError):
        module.NormalizedTrade(
            signal_timestamp=datetime(2020, 1, 1, 0, 0),
            entry_timestamp=datetime(2020, 1, 1, 0, 1),
            exit_timestamp=datetime(2020, 1, 1, 0, 2),
            normalized_return=Decimal("NaN"),
        )


def test_normalized_concentration_uses_phase3_ceiling_and_tie_break() -> None:
    module = _module()

    trades = tuple(
        module.NormalizedTrade(
            signal_timestamp=datetime(2020, 1, 1, 0, i),
            entry_timestamp=datetime(2020, 1, 1, 1, i),
            exit_timestamp=datetime(2020, 1, 1, 1, i),
            normalized_return=Decimal("1"),
        )
        for i in range(59)
    ) + tuple(
        module.NormalizedTrade(
            signal_timestamp=datetime(2020, 1, 2, 0, i),
            entry_timestamp=datetime(2020, 1, 2, 1, i),
            exit_timestamp=datetime(2020, 1, 2, 1, i),
            normalized_return=Decimal("-1"),
        )
        for i in range(41)
    )

    result = module.evaluate_normalized_concentration(trades)

    assert result.top_one_percent_count == 1
    assert result.top_five_percent_count == 5
    assert (
        result.cumulative_excluding_top_one_percent
        == Decimal("17")
    )


def test_normalized_temporal_uses_frozen_segments_and_windows() -> None:
    module = _module()

    yearly = {
        2016: Decimal("1"),
        2017: Decimal("2"),
        2018: Decimal("3"),
        2019: Decimal("4"),
        2020: Decimal("5"),
        2021: Decimal("6"),
        2022: Decimal("7"),
        2023: Decimal("8"),
        2024: Decimal("9"),
        2025: Decimal("10"),
        2026: Decimal("11"),
    }

    result = module.evaluate_normalized_temporal(yearly)

    assert result.first_half == Decimal("15")
    assert result.second_half == Decimal("51")

    # 2015 contributes zero because evaluated trade evidence begins in 2016.
    assert result.early == Decimal("6")
    assert result.middle == Decimal("22")
    assert result.late == Decimal("38")

    assert result.active_years == 11
    assert result.positive_years == 11
    assert result.negative_years == 0

    assert result.rolling_window_count == 9
    assert result.nonpositive_rolling_windows == 0


def test_normalized_temporal_counts_nonpositive_rolling_windows_exactly() -> None:
    module = _module()

    yearly = {
        2016: Decimal("-1"),
        2017: Decimal("-1"),
        2018: Decimal("-1"),
        2019: Decimal("10"),
        2020: Decimal("10"),
        2021: Decimal("10"),
        2022: Decimal("10"),
        2023: Decimal("10"),
        2024: Decimal("10"),
        2025: Decimal("10"),
        2026: Decimal("10"),
    }

    result = module.evaluate_normalized_temporal(yearly)

    assert result.rolling_window_count == 9
    assert result.nonpositive_rolling_windows == 1


def _evidence(**overrides):
    module = _module()

    values = dict(
        input_valid=True,
        trade_count=100,
        active_year_count=11,
        normalized_cumulative_positive=True,
        normalized_mean_positive=True,
        fixed_segments_positive=True,
        second_half_positive=True,
        majority_active_years_positive=True,
        nonpositive_rolling_window_count=0,
        rolling_window_count=9,
        positive_after_top_one_percent_removal=True,
    )
    values.update(overrides)

    return module.NormalizedEvidence(**values)


def test_generation2a_classification_precedence_is_frozen() -> None:
    module = _module()

    assert (
        module.classify_normalized_robustness(
            _evidence(input_valid=False)
        )
        == "N5"
    )

    assert (
        module.classify_normalized_robustness(
            _evidence(
                normalized_cumulative_positive=False,
                fixed_segments_positive=False,
                positive_after_top_one_percent_removal=False,
            )
        )
        == "N4"
    )

    assert (
        module.classify_normalized_robustness(
            _evidence(
                fixed_segments_positive=False,
                positive_after_top_one_percent_removal=False,
            )
        )
        == "N2"
    )

    assert (
        module.classify_normalized_robustness(
            _evidence(
                positive_after_top_one_percent_removal=False
            )
        )
        == "N3"
    )

    assert (
        module.classify_normalized_robustness(
            _evidence()
        )
        == "N1"
    )


def test_n5_requires_minimum_trade_and_year_support() -> None:
    module = _module()

    assert (
        module.classify_normalized_robustness(
            _evidence(trade_count=29)
        )
        == "N5"
    )

    assert (
        module.classify_normalized_robustness(
            _evidence(active_year_count=2)
        )
        == "N5"
    )


def test_n2_uses_exact_half_rolling_window_boundary() -> None:
    module = _module()

    assert (
        module.classify_normalized_robustness(
            _evidence(
                nonpositive_rolling_window_count=4,
                rolling_window_count=9,
            )
        )
        == "N1"
    )

    assert (
        module.classify_normalized_robustness(
            _evidence(
                nonpositive_rolling_window_count=5,
                rolling_window_count=9,
            )
        )
        == "N2"
    )


def test_primary_classification_has_no_cost_input() -> None:
    module = _module()

    names = set(
        module.NormalizedEvidence.__dataclass_fields__
    )

    assert "cost" not in names
    assert "net_return" not in names
    assert "positive_at_any_positive_cost" not in names
    assert "independent_cost_reference_available" not in names
