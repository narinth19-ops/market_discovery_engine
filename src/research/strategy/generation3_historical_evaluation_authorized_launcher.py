"""Authorized Generation-3 historical-evaluation launcher boundary.

This module binds the frozen M76/M77/M78 authorities without mutating the
frozen runner or result materializer. Importing this module never evaluates
historical outcomes and never creates a result.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


GENERATION3_RUNTIME_IMPLEMENTATION_FREEZE_IDENTITY = (
    "sha256:f60e1b5f8d236aea424e42fcd5246235f6724d4354f45f23480b58da20eb93b1"
)
GENERATION3_RUNTIME_INPUT_DESTINATION_PREFLIGHT_IDENTITY = (
    "sha256:20de2f76dad62794afa6023e535b64a983098d1ea22e982802a94c115680169c"
)
GENERATION3_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY = (
    "sha256:71f86f0e6fbb585dfaaeb24a338bfa6e432f9b669978c694c87941580cb7bf52"
)

GENERATION3_FROZEN_RUNNER_REQUIRED = True
GENERATION3_FROZEN_MATERIALIZER_REQUIRED = True
GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED = True

GENERATION3_ONE_SHOT_EXECUTION = True
GENERATION3_RESULT_OVERWRITE_ALLOWED = False

GENERATION3_OPTIMIZATION_ALLOWED = False
GENERATION3_PARAMETER_MUTATION_ALLOWED = False
GENERATION3_BROKER_SELECTION_ALLOWED = False
GENERATION3_LIVE_EXECUTION_AUTHORIZED = False

GENERATION3_ACTUAL_INVOCATION_PERFORMED = False

_M76 = Path(
    "docs/strategy-research/generation-3/"
    "76-generation-3-runtime-implementation-identity-freeze.json"
)
_M77 = Path(
    "docs/strategy-research/generation-3/"
    "77-generation-3-runtime-input-and-result-destination-preflight.json"
)
_M78 = Path(
    "docs/strategy-research/generation-3/"
    "78-generation-3-runtime-historical-evaluation-execution-authorization.json"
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


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def _load(path: Path) -> dict:
    return json.loads(path.read_text())


def verify_generation3_authorized_launcher_authority() -> None:
    """Verify the exact frozen authority chain without evaluating outcomes."""

    m76 = _load(_M76)
    m77 = _load(_M77)
    m78 = _load(_M78)

    if (
        m76["runtime_implementation_identity_freeze_identity"]
        != GENERATION3_RUNTIME_IMPLEMENTATION_FREEZE_IDENTITY
    ):
        raise RuntimeError("Generation-3 M76 authority mismatch")

    if (
        m77["runtime_input_and_result_destination_preflight_identity"]
        != GENERATION3_RUNTIME_INPUT_DESTINATION_PREFLIGHT_IDENTITY
    ):
        raise RuntimeError("Generation-3 M77 authority mismatch")

    if (
        m78["runtime_historical_evaluation_execution_authorization_identity"]
        != GENERATION3_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY
    ):
        raise RuntimeError("Generation-3 M78 authority mismatch")

    if m78["runtime_invocation_authorized"] is not True:
        raise RuntimeError("Generation-3 runtime invocation is not authorized")

    if m78["actual_runtime_invocation_performed"] is not False:
        raise RuntimeError("Generation-3 invocation already recorded")

    if _sha256(_RUNNER) != m76["runner_sha256"]:
        raise RuntimeError("Generation-3 frozen runner identity mismatch")

    if _sha256(_MATERIALIZER) != m76["materializer_sha256"]:
        raise RuntimeError("Generation-3 frozen materializer identity mismatch")

    if m77["canonical_result_destination"] != str(_RESULT):
        raise RuntimeError("Generation-3 result destination mismatch")

    if _RESULT.exists():
        raise RuntimeError(
            "Generation-3 historical result already exists; overwrite prohibited"
        )


def invoke_generation3_historical_evaluation_once() -> None:
    """Authorized launcher boundary; actual execution requires next milestone."""

    verify_generation3_authorized_launcher_authority()

    raise RuntimeError(
        "Generation-3 authority verified; actual historical invocation "
        "requires separate one-shot invocation milestone"
    )
