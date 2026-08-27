"""Generation-3 corrected historical result materializer boundary.

This module defines the deterministic result schema and identity contract for
the direction-qualified Generation-3 historical evaluation.

It intentionally does not:
- execute historical evaluation;
- authorize runtime invocation;
- authorize one-shot execution;
- write production historical results;
- mutate runtime inputs or frozen scientific parameters.

A fresh runtime execution authority and explicit materialization authorization
are required before the canonical historical result may be created.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from typing import Mapping


GENERATION3_FRESH_HISTORICAL_RESULT_MATERIALIZER_AUTHORITY_IDENTITY = (
    "sha256:81f2e2831f41482acd750e15717e5c8c"
    "44bebc37a9551667fea1479ca3e4a6f8"
)

GENERATION3_CORRECTED_RUNTIME_IMPLEMENTATION_IDENTITY_FREEZE_IDENTITY = (
    "sha256:27ac249804b461707bef5040896a0d34"
    "e4aa81d2a978bfea98a2ba42d65fc007"
)

GENERATION3_FRESH_RUNTIME_INPUT_AND_RESULT_DESTINATION_PREFLIGHT_IDENTITY = (
    "sha256:0747efac0715b30f4d05c8e2d63ccd"
    "ba837c2689ae66ba0c18192bf18fe57ee1"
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

GENERATION3_HISTORICAL_RESULT_DESTINATION = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

GENERATION3_RESULT_IDENTITY_ALGORITHM = (
    "SHA256_CANONICAL_JSON_SORT_KEYS_COMPACT_SEPARATORS"
)

GENERATION3_RESULT_OVERWRITE_ALLOWED = False
GENERATION3_RESULT_EXCLUSIVE_CREATE_REQUIRED = True

GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED = True
GENERATION3_RUNTIME_INPUT_MUTATION_ALLOWED = False
GENERATION3_SCIENTIFIC_PARAMETER_MUTATION_ALLOWED = False

GENERATION3_OPTIMIZATION_AUTHORIZED = False
GENERATION3_PARAMETER_SEARCH_ALLOWED = False

GENERATION3_BROKER_SELECTION_AUTHORIZED = False
GENERATION3_LIVE_EXECUTION_AUTHORIZED = False

GENERATION3_RUNTIME_INVOCATION_AUTHORIZED = False
GENERATION3_RESULT_MATERIALIZATION_AUTHORIZED = False
GENERATION3_ONE_SHOT_EXECUTION_AUTHORIZED = False

GENERATION3_RUNTIME_EXECUTION_AUTHORITY_REQUIRED = True
GENERATION3_RUNNER_OUTPUT_REQUIRED = True

_SHA256_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")

_REQUIRED_RESULT_KEYS = {
    "schema_version",
    "strategy_scope",
    "qualified_direction",
    "qualified_hypothesis_count",
    "execution_contract_identity",
    "runtime_implementation_identity",
    "runtime_input_preflight_identity",
    "cost_scenarios",
    "hypothesis_results",
    "historical_evaluation_result_identity",
}


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def compute_generation3_historical_evaluation_result_identity(
    document: Mapping[str, object],
) -> str:
    """Compute canonical semantic identity excluding the identity field."""
    material = dict(document)
    material.pop("historical_evaluation_result_identity", None)
    return "sha256:" + hashlib.sha256(
        _canonical_bytes(material)
    ).hexdigest()


def _require_identity(value: object, name: str) -> str:
    if not isinstance(value, str) or _SHA256_IDENTITY.fullmatch(value) is None:
        raise ValueError(f"{name} must be canonical SHA-256 identity")
    return value


def validate_generation3_historical_evaluation_result(
    document: Mapping[str, object],
) -> None:
    """Validate the exact frozen Generation-3 result envelope."""
    if not isinstance(document, Mapping):
        raise TypeError("historical result must be a mapping")

    observed_keys = set(document)
    if observed_keys != _REQUIRED_RESULT_KEYS:
        raise ValueError("historical result schema mismatch")

    if document["schema_version"] != 1:
        raise ValueError("schema_version mismatch")

    if document["strategy_scope"] != GENERATION3_AUTHORIZED_STRATEGY_SCOPE:
        raise ValueError("strategy_scope mismatch")

    if document["qualified_direction"] != GENERATION3_QUALIFIED_DIRECTION:
        raise ValueError("qualified_direction mismatch")

    if (
        document["qualified_hypothesis_count"]
        != GENERATION3_QUALIFIED_HYPOTHESIS_COUNT
    ):
        raise ValueError("qualified_hypothesis_count mismatch")

    _require_identity(
        document["execution_contract_identity"],
        "execution_contract_identity",
    )
    _require_identity(
        document["runtime_implementation_identity"],
        "runtime_implementation_identity",
    )
    _require_identity(
        document["runtime_input_preflight_identity"],
        "runtime_input_preflight_identity",
    )

    scenarios = document["cost_scenarios"]
    if (
        not isinstance(scenarios, list)
        or tuple(scenarios) != GENERATION3_AUTHORIZED_COST_SCENARIOS
    ):
        raise ValueError("cost_scenarios mismatch")

    hypothesis_results = document["hypothesis_results"]
    if not isinstance(hypothesis_results, list):
        raise ValueError("hypothesis_results must be a list")

    observed_identity = _require_identity(
        document["historical_evaluation_result_identity"],
        "historical_evaluation_result_identity",
    )

    expected_identity = (
        compute_generation3_historical_evaluation_result_identity(
            document
        )
    )

    if observed_identity != expected_identity:
        raise ValueError(
            "historical_evaluation_result_identity mismatch"
        )


def materialize_generation3_historical_evaluation_result(
    *_args: object,
    destination: Path | None = None,
    **_kwargs: object,
) -> None:
    """Fail closed until fresh one-shot runtime/materialization authority exists."""
    del _args, _kwargs

    target = destination or GENERATION3_HISTORICAL_RESULT_DESTINATION

    if target.exists():
        raise RuntimeError(
            "Generation-3 historical result already exists; overwrite prohibited"
        )

    raise RuntimeError(
        "Generation-3 historical result materialization is not authorized: "
        "fresh runtime execution and one-shot materialization authority required"
    )


# Compatibility aliases for non-authoritative structural callers.
GENERATION3_DETERMINISTIC_RESULT_SCHEMA_REQUIRED = True
GENERATION3_CANONICAL_RESULT_DESTINATION_REQUIRED = True
GENERATION3_RESULT_ONE_SHOT = True
GENERATION3_RESULT_MATERIALIZER_REQUIRED = True

GENERATION3_OPTIMIZATION_ALLOWED = GENERATION3_OPTIMIZATION_AUTHORIZED
GENERATION3_PARAMETER_MUTATION_ALLOWED = (
    GENERATION3_SCIENTIFIC_PARAMETER_MUTATION_ALLOWED
)
GENERATION3_BROKER_SELECTION_ALLOWED = (
    GENERATION3_BROKER_SELECTION_AUTHORIZED
)
