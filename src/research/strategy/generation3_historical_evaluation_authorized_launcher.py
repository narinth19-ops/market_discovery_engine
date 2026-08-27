"""Fresh authorized Generation-3 historical-evaluation launcher boundary.

This launcher verifies the fresh corrected Generation-3 authority chain:

M134 corrected runtime implementation identity freeze
-> M135 fresh runtime input/result destination preflight
-> M138 corrected historical result materializer implementation identity freeze
-> M139 fresh one-shot historical runtime execution authorization.

This boundary does not execute the historical evaluation, materialize a result,
inspect historical PnL, consume the one-shot authorization, mutate scientific
parameters, select a broker, or authorize live execution.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


GENERATION3_CORRECTED_RUNTIME_IMPLEMENTATION_IDENTITY_FREEZE_IDENTITY = (
    "sha256:27ac249804b461707bef5040896a0d34"
    "e4aa81d2a978bfea98a2ba42d65fc007"
)

GENERATION3_FRESH_RUNTIME_INPUT_AND_RESULT_DESTINATION_PREFLIGHT_IDENTITY = (
    "sha256:0747efac0715b30f4d05c8e2d63ccd"
    "ba837c2689ae66ba0c18192bf18fe57ee1"
)

GENERATION3_CORRECTED_HISTORICAL_RESULT_MATERIALIZER_IDENTITY_FREEZE_IDENTITY = (
    "sha256:b9319cb9787416ef6d588ce37a1282d9"
    "bbfbc1d04cc8e14b98004c8045f2d078"
)

GENERATION3_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY = (
    "sha256:793358790e58db93abcbf76e5a26ef48"
    "86dfe63237d298f3a795b6dc877f4f91"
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

GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED = True
GENERATION3_RUNTIME_INPUT_MUTATION_ALLOWED = False
GENERATION3_SCIENTIFIC_PARAMETER_MUTATION_ALLOWED = False

GENERATION3_OPTIMIZATION_AUTHORIZED = False
GENERATION3_PARAMETER_SEARCH_ALLOWED = False

GENERATION3_BROKER_SELECTION_ALLOWED = False
GENERATION3_BROKER_SPECIFIC_EXECUTION_AUTHORIZED = False
GENERATION3_LIVE_EXECUTION_AUTHORIZED = False

GENERATION3_ACTUAL_INVOCATION_PERFORMED = False


_M134 = Path(
    "docs/strategy-research/generation-3/"
    "134-generation-3-corrected-runtime-implementation-identity-freeze.json"
)

_M135 = Path(
    "docs/strategy-research/generation-3/"
    "135-generation-3-fresh-runtime-input-and-result-destination-preflight.json"
)

_M138 = Path(
    "docs/strategy-research/generation-3/"
    "138-generation-3-corrected-historical-result-materializer-"
    "implementation-identity-freeze.json"
)

_M139 = Path(
    "docs/strategy-research/generation-3/"
    "139-generation-3-fresh-historical-runtime-execution-authorization.json"
)

_EXECUTION_CONTRACT = Path(
    "src/research/strategy/execution_contract.py"
)

_EVALUATOR = Path(
    "src/research/strategy/fixed_hypothesis_backtest.py"
)

_RUNNER = Path(
    "src/research/strategy/generation3_historical_evaluation_runner.py"
)

_MATERIALIZER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_result_materializer.py"
)

_RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load(path: Path) -> dict:
    return json.loads(path.read_text())


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def verify_generation3_authorized_launcher_authority() -> None:
    """Verify fresh frozen authority without evaluating historical outcomes."""

    m134 = _load(_M134)
    m135 = _load(_M135)
    m138 = _load(_M138)
    m139 = _load(_M139)

    if (
        m134[
            "corrected_runtime_implementation_identity_freeze_identity"
        ]
        != GENERATION3_CORRECTED_RUNTIME_IMPLEMENTATION_IDENTITY_FREEZE_IDENTITY
    ):
        raise RuntimeError("Generation-3 M134 authority mismatch")

    if (
        m135[
            "fresh_runtime_input_and_result_destination_preflight_identity"
        ]
        != GENERATION3_FRESH_RUNTIME_INPUT_AND_RESULT_DESTINATION_PREFLIGHT_IDENTITY
    ):
        raise RuntimeError("Generation-3 M135 authority mismatch")

    if (
        m138[
            "corrected_historical_result_materializer_"
            "implementation_identity_freeze_identity"
        ]
        != GENERATION3_CORRECTED_HISTORICAL_RESULT_MATERIALIZER_IDENTITY_FREEZE_IDENTITY
    ):
        raise RuntimeError("Generation-3 M138 authority mismatch")

    if (
        m139[
            "fresh_historical_runtime_execution_authorization_identity"
        ]
        != GENERATION3_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY
    ):
        raise RuntimeError("Generation-3 M139 authority mismatch")

    if m139["runtime_invocation_authorized"] is not True:
        raise RuntimeError(
            "Generation-3 historical runtime invocation is not authorized"
        )

    if m139["actual_runtime_invocation_performed"] is not False:
        raise RuntimeError(
            "Generation-3 historical invocation already performed"
        )

    if m139["authorization_reusable_after_invocation"] is not False:
        raise RuntimeError(
            "Generation-3 authorization reuse policy mismatch"
        )

    if (
        m139["strategy_scope"]
        != GENERATION3_AUTHORIZED_STRATEGY_SCOPE
    ):
        raise RuntimeError("Generation-3 strategy scope mismatch")

    if (
        m139["qualified_direction"]
        != GENERATION3_QUALIFIED_DIRECTION
    ):
        raise RuntimeError("Generation-3 qualified direction mismatch")

    if (
        m139["qualified_hypothesis_count"]
        != GENERATION3_QUALIFIED_HYPOTHESIS_COUNT
    ):
        raise RuntimeError(
            "Generation-3 qualified hypothesis count mismatch"
        )

    if (
        m135["historical_result_destination"]
        != str(_RESULT)
    ):
        raise RuntimeError(
            "Generation-3 historical result destination mismatch"
        )

    if m135["result_overwrite_allowed"] is not False:
        raise RuntimeError(
            "Generation-3 result overwrite policy mismatch"
        )

    if _RESULT.exists():
        raise RuntimeError(
            "Generation-3 historical result already exists; "
            "overwrite prohibited"
        )

    if (
        _sha256(_EXECUTION_CONTRACT)
        != m134["execution_contract_implementation_identity"]
    ):
        raise RuntimeError(
            "Generation-3 execution contract implementation mismatch"
        )

    if (
        _sha256(_EVALUATOR)
        != m134["fixed_hypothesis_backtest_implementation_identity"]
    ):
        raise RuntimeError(
            "Generation-3 evaluator implementation mismatch"
        )

    if (
        _sha256(_RUNNER)
        != m134["historical_evaluation_runner_implementation_identity"]
    ):
        raise RuntimeError(
            "Generation-3 runner implementation mismatch"
        )

    if (
        _sha256(_MATERIALIZER)
        != m138[
            "historical_result_materializer_implementation_identity"
        ]
    ):
        raise RuntimeError(
            "Generation-3 materializer implementation mismatch"
        )

    for document, name in (
        (m135, "M135"),
        (m138, "M138"),
        (m139, "M139"),
    ):
        if (
            document["qualified_direction"]
            != GENERATION3_QUALIFIED_DIRECTION
        ):
            raise RuntimeError(
                f"Generation-3 {name} direction mismatch"
            )

        if (
            document["qualified_hypothesis_count"]
            != GENERATION3_QUALIFIED_HYPOTHESIS_COUNT
        ):
            raise RuntimeError(
                f"Generation-3 {name} family count mismatch"
            )

    if (
        m138["take_profit_atr14_multiple"]
        != GENERATION3_TAKE_PROFIT_ATR14_MULTIPLE
        or m138["stop_loss_atr14_multiple"]
        != GENERATION3_STOP_LOSS_ATR14_MULTIPLE
    ):
        raise RuntimeError(
            "Generation-3 TP/SL authority mismatch"
        )

    if (
        m138["entry_timestamp_semantics"]
        != GENERATION3_ENTRY_TIMESTAMP_SEMANTICS
        or m138["entry_price_semantics"]
        != GENERATION3_ENTRY_PRICE_SEMANTICS
    ):
        raise RuntimeError(
            "Generation-3 entry semantics mismatch"
        )

    if (
        m138["ambiguous_same_bar_barrier_treatment"]
        != GENERATION3_AMBIGUOUS_SAME_BAR_BARRIER_TREATMENT
    ):
        raise RuntimeError(
            "Generation-3 same-bar treatment mismatch"
        )

    if (
        m138["timeout_maximum_holding_horizon"]
        != GENERATION3_TIMEOUT_MAXIMUM_HOLDING_HORIZON
        or m138["timeout_unit"]
        != GENERATION3_TIMEOUT_UNIT
    ):
        raise RuntimeError(
            "Generation-3 timeout authority mismatch"
        )

    if (
        str(m138["position_sizing_magnitude"])
        != GENERATION3_POSITION_SIZING_MAGNITUDE
    ):
        raise RuntimeError(
            "Generation-3 position sizing authority mismatch"
        )


def invoke_generation3_historical_evaluation_once() -> None:
    """Verify fresh authority; actual invocation remains a separate milestone."""

    verify_generation3_authorized_launcher_authority()

    raise RuntimeError(
        "Generation-3 fresh one-shot historical execution authority verified; "
        "actual historical evaluation invocation requires the separate "
        "one-shot execution milestone"
    )


# Structural compatibility aliases only.
GENERATION3_ONE_SHOT_EXECUTION = GENERATION3_ONE_SHOT_EXECUTION_REQUIRED
GENERATION3_OPTIMIZATION_ALLOWED = GENERATION3_OPTIMIZATION_AUTHORIZED
GENERATION3_PARAMETER_MUTATION_ALLOWED = (
    GENERATION3_SCIENTIFIC_PARAMETER_MUTATION_ALLOWED
)
