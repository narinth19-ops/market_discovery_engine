"""Generation-3 corrected historical-evaluation runner boundary.

This module binds the corrected frozen Generation-3 execution contract and
provides an explicit evaluator factory for the direction-qualified historical
runtime.

It intentionally does not:
- execute historical evaluation;
- write or materialize results;
- optimize parameters;
- mutate frozen scientific authorities;
- select a broker;
- authorize live execution.

A separate corrected runtime implementation closure, identity freeze,
input/result preflight, materializer authority, and one-shot execution
authorization are required before the first historical result may exist.
"""

from __future__ import annotations

from typing import NoReturn

try:
    from .execution_contract import (
        StrategyExecutionContract,
        fixed_generation3_execution_contract,
    )
    from .fixed_hypothesis_backtest import FixedHypothesisBacktestEvaluator
except ImportError:
    from src.research.strategy.execution_contract import (
        StrategyExecutionContract,
        fixed_generation3_execution_contract,
    )
    from src.research.strategy.fixed_hypothesis_backtest import (
        FixedHypothesisBacktestEvaluator,
    )


GENERATION3_CORRECTED_RUNTIME_ADAPTER_CONTRACT_IDENTITY = (
    "sha256:18aa16fae464463d20c1959f4802ae37"
    "aee4466c30d4b90b75c85280649a32ae"
)

GENERATION3_CORRECTED_EXECUTION_CONTRACT_BOUNDARY_IDENTITY = (
    "sha256:3aae3e5680d2beac2f378188cb49fa8b"
    "dd667cc570cdfb52e23db3c9a0bcc011"
)

GENERATION3_OWNER_TP_SL_BARRIER_POLICY_AUTHORITY_IDENTITY = (
    "sha256:89f843247c2599021c0a992ed7976f6b"
    "da634c6a965055d934950278457d5193"
)

GENERATION3_QUALIFIED_DIRECTION = "SHORT"
GENERATION3_QUALIFIED_HYPOTHESIS_COUNT = 5

GENERATION3_ENTRY_TIMESTAMP_SEMANTICS = (
    "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
)
GENERATION3_ENTRY_PRICE_SEMANTICS = (
    "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
)

GENERATION3_TAKE_PROFIT_ATR14_MULTIPLE = 1.25
GENERATION3_STOP_LOSS_ATR14_MULTIPLE = 0.90

GENERATION3_AMBIGUOUS_SAME_BAR_BARRIER_TREATMENT = (
    "EXCLUDE_EXPLICITLY"
)

GENERATION3_POSITION_SIZING_MAGNITUDE = "0.001"

GENERATION3_TIMEOUT_MAXIMUM_HOLDING_HORIZON = 10
GENERATION3_TIMEOUT_UNIT = "bars"

GENERATION3_AUTHORIZED_COST_SCENARIOS = (
    "S00_EXPLICIT_ZERO",
    "S01_SPREAD",
    "S02_COMMISSION",
    "S03_SLIPPAGE",
    "S04_FINANCING",
    "S05_JOINT",
)

GENERATION3_AUTHORIZED_STRATEGY_SCOPE = (
    "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
)

GENERATION3_EXPLICIT_EXECUTION_CONTRACT_REQUIRED = True
GENERATION3_IMPLICIT_GENERATION1_FALLBACK_ALLOWED = False

GENERATION3_OPTIMIZATION_AUTHORIZED = False
GENERATION3_PARAMETER_SEARCH_ALLOWED = False

GENERATION3_POSITION_SIZING_MUTATION_ALLOWED = False
GENERATION3_TIMEOUT_MUTATION_ALLOWED = False
GENERATION3_COST_SCENARIO_REMOVAL_ALLOWED = False

GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED = True
GENERATION3_RUNTIME_INPUT_MUTATION_ALLOWED = False

GENERATION3_BROKER_SELECTION_ALLOWED = False
GENERATION3_BROKER_SPECIFIC_EXECUTION_AUTHORIZED = False
GENERATION3_LIVE_EXECUTION_AUTHORIZED = False

GENERATION3_RESULT_MATERIALIZER_REQUIRED = True
GENERATION3_RUNNER_RESULT_WRITE_ALLOWED = False

GENERATION3_ONE_SHOT_EXECUTION_REQUIRED = True
GENERATION3_RESULT_OVERWRITE_ALLOWED = False

GENERATION3_RUNTIME_INVOCATION_AUTHORIZED = False


def generation3_historical_execution_contract() -> StrategyExecutionContract:
    """Return the exact corrected Generation-3 execution contract."""
    contract = fixed_generation3_execution_contract()

    if contract.direction != -1:
        raise RuntimeError("Generation-3 historical contract direction mismatch")

    if (
        contract.entry_timing
        != "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN"
    ):
        raise RuntimeError("Generation-3 historical entry timing mismatch")

    if contract.atr_authority != "CONDITION_BAR_ATR14":
        raise RuntimeError("Generation-3 historical ATR authority mismatch")

    if contract.take_profit_atr_multiple != 1.25:
        raise RuntimeError("Generation-3 historical take-profit mismatch")

    if contract.stop_loss_atr_multiple != 0.90:
        raise RuntimeError("Generation-3 historical stop-loss mismatch")

    if contract.timeout_bars != 10:
        raise RuntimeError("Generation-3 historical timeout mismatch")

    if (
        contract.collision_policy
        != "AMBIGUOUS_SAME_BAR_BOTH_HIT_EXCLUDE_EXPLICITLY"
    ):
        raise RuntimeError("Generation-3 historical collision policy mismatch")

    return contract


def generation3_historical_backtest_evaluator(
) -> FixedHypothesisBacktestEvaluator:
    """Construct the evaluator with the G3 contract explicitly supplied."""
    return FixedHypothesisBacktestEvaluator(
        contract=generation3_historical_execution_contract()
    )


def run_generation3_historical_evaluation(
    *args: object,
    **kwargs: object,
) -> NoReturn:
    """Fail closed until fresh runtime/materializer authorities are frozen."""
    del args, kwargs

    raise RuntimeError(
        "Generation-3 historical evaluation runtime invocation is not "
        "authorized: corrected runtime implementation identities, result "
        "materializer, input/result preflight, and fresh one-shot runtime "
        "execution authority must be frozen first"
    )
