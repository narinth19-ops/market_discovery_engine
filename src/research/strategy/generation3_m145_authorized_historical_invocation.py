"""Post-M145 Generation-3 one-shot historical invocation boundary.

This module is intentionally separate from the M144-frozen launcher and
production-ingress implementation.

Importing this module does not:
- execute historical evaluation;
- consume M145;
- create historical_evaluation_result.json;
- inspect PnL or trade counts;
- mutate the frozen scientific contract.

The actual production orchestration remains fail-closed until its exact
execution wiring is independently tested and frozen.
"""

from __future__ import annotations

from .generation3_historical_evaluation_authorized_launcher import (
    invoke_generation3_historical_evaluation_once,
)


GENERATION3_POST_M144_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY = (
    "sha256:94cfff15f5ae5a2edd347302aaa039d7"
    "cef0b5c14bd4e1f4006c8601bbb04703"
)

GENERATION3_AUTHORIZED_STRATEGY_SCOPE = (
    "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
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

GENERATION3_TIMEOUT_MAXIMUM_HOLDING_HORIZON = 10
GENERATION3_TIMEOUT_UNIT = "bars"

GENERATION3_POSITION_SIZING_MAGNITUDE = "0.001"

GENERATION3_AUTHORIZED_COST_SCENARIOS = (
    "S00_EXPLICIT_ZERO",
    "S01_SPREAD",
    "S02_COMMISSION",
    "S03_SLIPPAGE",
    "S04_FINANCING",
    "S05_JOINT",
)

GENERATION3_ONE_SHOT_EXECUTION_REQUIRED = True
GENERATION3_AUTHORIZATION_REUSABLE_AFTER_INVOCATION = False
GENERATION3_RESULT_OVERWRITE_ALLOWED = False

GENERATION3_RUNTIME_INPUT_MUTATION_ALLOWED = False
GENERATION3_SCIENTIFIC_PARAMETER_MUTATION_ALLOWED = False
GENERATION3_OPTIMIZATION_AUTHORIZED = False
GENERATION3_PARAMETER_SEARCH_ALLOWED = False

GENERATION3_ACTUAL_INVOCATION_PERFORMED = False

# M147 production orchestration requirements.
#
# These flags describe the exact production wiring boundary only.
# They do not authorize or perform historical execution.

GENERATION3_PRODUCTION_RUNTIME_INGRESS_REQUIRED = True
GENERATION3_PRODUCTION_RUNTIME_INPUT_MUTATION_ALLOWED = False

GENERATION3_EXECUTE_ALL_COST_SCENARIOS = True

GENERATION3_DETERMINISTIC_RESULT_PAYLOAD_REQUIRED = True
GENERATION3_RESULT_IDENTITY_REQUIRED_BEFORE_PUBLICATION = True

GENERATION3_RESULT_EXCLUSIVE_CREATE_REQUIRED = True


def orchestrate_generation3_m145_historical_evaluation_once() -> None:
    """Production orchestration boundary; execution remains fail-closed.

    The eventual implementation must connect only the frozen production
    ingress, exact five SHORT hypotheses, six frozen cost scenarios,
    deterministic result construction, and exclusive-create publication.

    M147 does not execute historical outcomes or consume M145.
    """
    raise RuntimeError(
        "Generation-3 M145 production orchestration wiring is defined, "
        "but actual one-shot historical execution remains a separate milestone"
    )


def execute_generation3_m145_authorized_historical_evaluation_once() -> None:
    """Fail closed before the independently tested production orchestration."""
    raise RuntimeError(
        "Generation-3 M145 one-shot authority is frozen, but actual "
        "production historical invocation orchestration is not yet implemented"
    )
