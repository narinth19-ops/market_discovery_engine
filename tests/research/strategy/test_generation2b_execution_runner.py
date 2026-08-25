from __future__ import annotations

import importlib


def test_generation2b_execution_runner_exists() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    assert hasattr(module, "run_generation2b_execution")


def test_runner_freezes_corrected_manifest_identity() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    assert (
        module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        == "sha256:"
        "d9b48ce549102049cace185852ae1a926c0eb604b92d40854bdb76c9888a3cfc"
    )


def test_runner_freezes_complete_family() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    assert len(module.GENERATION2B_STRATEGY_IDS) == 9


def test_runner_exposes_execution_result_boundary() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    assert hasattr(module, "Generation2BExecutionResult")


def _row(
    strategy_id: str,
):
    from decimal import Decimal

    from src.research.strategy.generation2a_normalized_ledger_ingress import (
        Generation2ALedgerRow,
    )

    return Generation2ALedgerRow(
        strategy_hypothesis_id=strategy_id,
        signal_timestamp="2016-01-01T00:00:00",
        entry_timestamp="2016-01-01T00:01:00",
        exit_timestamp="2016-01-01T00:02:00",
        entry_price=Decimal("2000"),
        atr_at_signal=Decimal("10"),
        gross_price_return=Decimal("0.0015"),
        gross_barrier_return=Decimal("0.3"),
        exit_reason="TAKE_PROFIT",
        holding_bars=1,
        same_bar_collision_flag=False,
        gap_flag=False,
        cost_mode="GROSS_ONLY",
    )


def _family():
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    return {
        strategy_id: (_row(strategy_id),)
        for strategy_id in module.GENERATION2B_STRATEGY_IDS
    }


def test_runner_executes_complete_family_internally() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    result = module.run_generation2b_execution(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        ledgers=_family(),
    )

    assert len(result.batch_result.results) == 9


def test_runner_rejects_incomplete_family() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    family = _family()
    family.pop(module.GENERATION2B_STRATEGY_IDS[-1])

    import pytest

    with pytest.raises(ValueError):
        module.run_generation2b_execution(
            execution_manifest_identity=(
                module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
            ),
            ledgers=family,
        )


def test_runner_rejects_wrong_manifest_before_execution() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    import pytest

    with pytest.raises(
        ValueError,
        match="corrected execution manifest identity mismatch",
    ):
        module.run_generation2b_execution(
            execution_manifest_identity="sha256:" + "0" * 64,
            ledgers=_family(),
        )


def test_runner_batch_result_preserves_frozen_family_order() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    family = _family()
    reversed_family = dict(reversed(tuple(family.items())))

    result = module.run_generation2b_execution(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        ledgers=reversed_family,
    )

    assert tuple(
        item.strategy_hypothesis_id
        for item in result.batch_result.results
    ) == module.GENERATION2B_STRATEGY_IDS


def _g2a_references():
    from decimal import Decimal

    module = importlib.import_module(
        "src.research.strategy."
        "generation2b_risk_normalized_reconciliation"
    )
    runner = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    return tuple(
        module.Generation2AReconciliationReference(
            strategy_hypothesis_id=strategy_id,
            classification="N5",
            normalized_cumulative=Decimal("0.3"),
            normalized_mean=Decimal("0.3"),
            early=Decimal("0.3"),
            middle=Decimal("0"),
            late=Decimal("0"),
            second_half=Decimal("0"),
            positive_year_count=1,
            negative_year_count=0,
            active_year_count=1,
            nonpositive_rolling_window_count=8,
            rolling_window_count=9,
            top_one_percent_count=1,
            top_one_percent_contribution=Decimal("1"),
            cumulative_excluding_top_one_percent=Decimal("0"),
        )
        for strategy_id in runner.GENERATION2B_STRATEGY_IDS
    )

def test_runner_requires_complete_g2a_reconciliation_family() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    references = _g2a_references()[:-1]

    import pytest

    with pytest.raises(ValueError):
        module.run_generation2b_execution(
            execution_manifest_identity=(
                module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
            ),
            ledgers=_family(),
            g2a_references=references,
        )


def test_runner_returns_reconciliation_for_every_strategy() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    result = module.run_generation2b_execution(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        ledgers=_family(),
        g2a_references=_g2a_references(),
    )

    assert len(result.reconciliation_results) == 9
    assert all(
        item.reconciled
        for item in result.reconciliation_results
    )


def test_runner_reconciliation_preserves_family_order() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    result = module.run_generation2b_execution(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        ledgers=_family(),
        g2a_references=_g2a_references(),
    )

    assert tuple(
        item.strategy_hypothesis_id
        for item in result.reconciliation_results
    ) == module.GENERATION2B_STRATEGY_IDS


def test_execution_result_exposes_reconciliation_boundary() -> None:
    module = importlib.import_module(
        "src.research.strategy.generation2b_execution_runner"
    )

    result = module.run_generation2b_execution(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        ledgers=_family(),
        g2a_references=_g2a_references(),
    )

    assert hasattr(result, "reconciliation_results")
