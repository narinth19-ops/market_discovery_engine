from __future__ import annotations

import inspect
from pathlib import Path

import pytest

from src.research.strategy.execution_contract import (
    fixed_generation3_execution_contract,
)
from src.research.strategy.fixed_hypothesis_backtest import (
    FixedHypothesisBacktestEvaluator,
)
from src.research.strategy import generation3_historical_evaluation_runner as runner


RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M132 = (
    "sha256:"
    "18aa16fae464463d20c1959f4802ae37aee4466c30d4b90b75c85280649a32ae"
)


def test_runner_binds_m132_contract_identity() -> None:
    assert (
        runner.GENERATION3_CORRECTED_RUNTIME_ADAPTER_CONTRACT_IDENTITY
        == M132
    )


def test_runner_exposes_corrected_generation3_contract_factory() -> None:
    contract = runner.generation3_historical_execution_contract()

    expected = fixed_generation3_execution_contract()

    assert contract == expected
    assert contract.contract_identity == expected.contract_identity


def test_runner_contract_is_exact_short_generation3_contract() -> None:
    contract = runner.generation3_historical_execution_contract()

    assert contract.direction == -1
    assert (
        contract.entry_timing
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN"
    )
    assert contract.atr_authority == "CONDITION_BAR_ATR14"
    assert contract.take_profit_atr_multiple == pytest.approx(1.25)
    assert contract.stop_loss_atr_multiple == pytest.approx(0.90)
    assert contract.timeout_bars == 10
    assert (
        contract.collision_policy
        == "AMBIGUOUS_SAME_BAR_BOTH_HIT_EXCLUDE_EXPLICITLY"
    )


def test_runner_constructs_evaluator_with_explicit_g3_contract() -> None:
    evaluator = runner.generation3_historical_backtest_evaluator()

    assert isinstance(evaluator, FixedHypothesisBacktestEvaluator)
    assert evaluator.contract == fixed_generation3_execution_contract()


def test_runner_does_not_use_implicit_generation1_fallback() -> None:
    source = inspect.getsource(runner)

    assert "fixed_generation1_execution_contract" not in source
    assert (
        "FixedHypothesisBacktestEvaluator()"
        not in source
    )


def test_runner_requires_explicit_generation3_contract_binding() -> None:
    assert runner.GENERATION3_EXPLICIT_EXECUTION_CONTRACT_REQUIRED is True
    assert runner.GENERATION3_IMPLICIT_GENERATION1_FALLBACK_ALLOWED is False


def test_runner_preserves_direction_qualified_scope() -> None:
    assert runner.GENERATION3_QUALIFIED_DIRECTION == "SHORT"
    assert runner.GENERATION3_QUALIFIED_HYPOTHESIS_COUNT == 5


def test_runner_preserves_barrier_and_timeout_authority() -> None:
    assert runner.GENERATION3_TAKE_PROFIT_ATR14_MULTIPLE == pytest.approx(1.25)
    assert runner.GENERATION3_STOP_LOSS_ATR14_MULTIPLE == pytest.approx(0.90)
    assert runner.GENERATION3_TIMEOUT_MAXIMUM_HOLDING_HORIZON == 10

    assert (
        runner.GENERATION3_AMBIGUOUS_SAME_BAR_BARRIER_TREATMENT
        == "EXCLUDE_EXPLICITLY"
    )


def test_runner_still_cannot_write_result() -> None:
    assert runner.GENERATION3_RUNNER_RESULT_WRITE_ALLOWED is False
    assert runner.GENERATION3_RESULT_MATERIALIZER_REQUIRED is True
    assert runner.GENERATION3_RESULT_OVERWRITE_ALLOWED is False


def test_runtime_invocation_remains_fail_closed() -> None:
    assert runner.GENERATION3_RUNTIME_INVOCATION_AUTHORIZED is False

    with pytest.raises(RuntimeError):
        runner.run_generation3_historical_evaluation()

    assert not RESULT.exists()


def test_no_historical_result_exists() -> None:
    assert not RESULT.exists()
