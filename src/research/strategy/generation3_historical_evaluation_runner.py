"""Generation-3 frozen historical-evaluation runner boundary.

This module binds the frozen Generation-3 scientific runtime contract.

It intentionally does not:
- execute historical evaluation;
- write or materialize results;
- optimize parameters;
- mutate frozen scientific authorities;
- select a broker;
- authorize live execution.

A separate materializer and final runtime execution authority are required
before the first historical result may exist.
"""

from __future__ import annotations

from typing import NoReturn


GENERATION3_RUNTIME_ADAPTER_CONTRACT_IDENTITY = (
    "sha256:28760f19ed28adbb5c05f6fd10ac51e6"
    "bbe30e560e564457debfc99fa76a634e"
)

GENERATION3_SCIENTIFIC_PRIMITIVE_IDENTITY = (
    "sha256:690b34cfb25850dd12493d2bf997165d"
    "de95fb2ed66a3f1f894dd94cbd9b2732"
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
    "COMPLETE_FROZEN_GENERATION3_FAMILY"
)

GENERATION3_OPTIMIZATION_AUTHORIZED = False
GENERATION3_PARAMETER_SEARCH_ALLOWED = False

GENERATION3_POSITION_SIZING_MUTATION_ALLOWED = False
GENERATION3_TIMEOUT_MUTATION_ALLOWED = False
GENERATION3_COST_SCENARIO_REMOVAL_ALLOWED = False

GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED = True

GENERATION3_BROKER_SELECTION_ALLOWED = False
GENERATION3_BROKER_SPECIFIC_EXECUTION_AUTHORIZED = False
GENERATION3_LIVE_EXECUTION_AUTHORIZED = False

GENERATION3_RESULT_MATERIALIZER_REQUIRED = True
GENERATION3_RUNNER_RESULT_WRITE_ALLOWED = False

GENERATION3_ONE_SHOT_EXECUTION_REQUIRED = True
GENERATION3_RESULT_OVERWRITE_ALLOWED = False

GENERATION3_RUNTIME_INVOCATION_AUTHORIZED = False


def run_generation3_historical_evaluation(*args: object, **kwargs: object) -> NoReturn:
    """Fail closed until final runtime authority and materializer are frozen."""
    del args, kwargs

    raise RuntimeError(
        "Generation-3 historical evaluation runtime invocation is not "
        "authorized: result materializer and final runtime execution "
        "authority must be frozen first"
    )
