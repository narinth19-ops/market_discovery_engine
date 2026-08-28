"""Frozen production invocation for Generation-3 controlled spread retry.

This module authorizes no new science.

It binds the production invocation to:
- the exact frozen M156 transport implementation;
- the exact M154 controlled-retry authority;
- the exact 8,907-cell retry universe;
- the exact canonical retry destinations.

Importing this module performs no network access and creates no artifacts.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from . import (
    generation3_spread_acquisition_controlled_retry_execution_v1
    as retry_execution,
)
from .generation3_spread_acquisition_controlled_retry_execution_v1 import (
    execute_generation3_spread_acquisition_controlled_retry_v1,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]

GENERATION3_RETRY_TRANSPORT_GIT_COMMIT = (
    "1c02a78379abcdb8e4c9ff5ae576c793fc5611a4"
)

GENERATION3_RETRY_TRANSPORT_SOURCE_PATH = Path(
    "src/research/strategy/"
    "generation3_spread_acquisition_controlled_retry_execution_v1.py"
)

GENERATION3_RETRY_TRANSPORT_SOURCE_SHA256 = (
    "1d6aaa883c2c8e9fb8d0d86a5ec2f5dc6cdada908fe871de0e610cb938ccc06d"
)

GENERATION3_RETRY_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "154-generation-3-spread-acquisition-controlled-retry-authority-v1.json"
)

GENERATION3_RETRY_AUTHORITY_IDENTITY = (
    "sha256:"
    "5ae6ec9a2a05b7dfdd2554fbd6b22a8399591bcd455c65d445fc7402ca8e5149"
)

GENERATION3_AUTHORIZED_RETRY_CELL_COUNT = 8907
GENERATION3_AUTHORIZED_CELL_SCOPE = "EXACT_RETRY_UNIVERSE_ONLY"

GENERATION3_RETRY_MANIFEST_PATH = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/acquisition_manifest.jsonl"
)

GENERATION3_RETRY_RESULT_PATH = Path(
    "results/strategy_research/generation_3/"
    "155-generation-3-spread-acquisition-controlled-retry-execution-v1.json"
)

GENERATION3_REPRESENTATIVENESS_ASSESSMENT_AUTHORIZED = False
GENERATION3_SPREAD_DISTRIBUTION_COMPUTATION_AUTHORIZED = False
GENERATION3_ECONOMIC_EVALUATION_AUTHORIZED = False

GENERATION3_RUNTIME_OVERRIDE_AUTHORIZED = False
GENERATION3_RETRY_CELL_UNIVERSE_MUTATION_AUTHORIZED = False
GENERATION3_RETRY_DESTINATION_OVERRIDE_AUTHORIZED = False

GENERATION3_PRODUCTION_INVOCATION_ONE_SHOT = True
GENERATION3_RESULT_OVERWRITE_AUTHORIZED = False


def _repository_path(path: Path) -> Path:
    if path.is_absolute():
        return path
    return REPOSITORY_ROOT / path


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_file_bytes(
    *,
    commit: str,
    path: Path,
) -> bytes:
    completed = subprocess.run(
        [
            "git",
            "show",
            f"{commit}:{path.as_posix()}",
        ],
        cwd=REPOSITORY_ROOT,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return completed.stdout


def _verify_transport_code_authority() -> None:
    source_path = _repository_path(
        GENERATION3_RETRY_TRANSPORT_SOURCE_PATH
    )

    if not source_path.is_file():
        raise ValueError(
            "Generation-3 retry transport source unavailable"
        )

    observed_worktree_sha = _sha256_file(source_path)

    if observed_worktree_sha != GENERATION3_RETRY_TRANSPORT_SOURCE_SHA256:
        raise ValueError(
            "Generation-3 retry transport source SHA-256 mismatch"
        )

    frozen_bytes = _git_file_bytes(
        commit=GENERATION3_RETRY_TRANSPORT_GIT_COMMIT,
        path=GENERATION3_RETRY_TRANSPORT_SOURCE_PATH,
    )

    frozen_sha = hashlib.sha256(frozen_bytes).hexdigest()

    if frozen_sha != GENERATION3_RETRY_TRANSPORT_SOURCE_SHA256:
        raise ValueError(
            "Generation-3 retry transport commit authority mismatch"
        )


def _verify_retry_authority() -> None:
    authority_path = _repository_path(
        GENERATION3_RETRY_AUTHORITY_PATH
    )

    if not authority_path.is_file():
        raise ValueError(
            "M154 controlled retry authority unavailable"
        )

    authority = json.loads(
        authority_path.read_text(encoding="utf-8")
    )

    if (
        authority.get(
            "spread_acquisition_controlled_retry_authority_identity"
        )
        != GENERATION3_RETRY_AUTHORITY_IDENTITY
    ):
        raise ValueError(
            "M154 controlled retry authority identity mismatch"
        )

    authorization = authority.get("authorization")

    if not isinstance(authorization, dict):
        raise ValueError(
            "M154 authorization object missing or invalid"
        )

    if (
        authorization.get("network_retry_authorized")
        is not True
    ):
        raise ValueError(
            "M154 does not authorize network retry"
        )

    if (
        authorization.get("authorized_cell_scope")
        != GENERATION3_AUTHORIZED_CELL_SCOPE
    ):
        raise ValueError(
            "M154 authorized cell scope mismatch"
        )

    if (
        authorization.get("retry_may_expand_cell_universe")
        is not False
    ):
        raise ValueError(
            "M154 retry universe expansion prohibition mismatch"
        )

    if (
        authorization.get(
            "spread_values_may_influence_retry_selection"
        )
        is not False
    ):
        raise ValueError(
            "M154 spread-selection prohibition mismatch"
        )

    if (
        authorization.get(
            "profitability_may_influence_retry_selection"
        )
        is not False
    ):
        raise ValueError(
            "M154 profitability-selection prohibition mismatch"
        )

    if (
        authorization.get(
            "representativeness_assessment_authorized"
        )
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes representativeness"
        )

    if (
        authorization.get(
            "spread_distribution_computation_authorized"
        )
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes spread distribution"
        )

    if (
        authorization.get("economic_evaluation_authorized")
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes economic evaluation"
        )


def _verify_exact_retry_universe() -> None:
    retry_cell_ids = retry_execution._authorized_retry_cell_ids()

    if len(retry_cell_ids) != GENERATION3_AUTHORIZED_RETRY_CELL_COUNT:
        raise ValueError(
            "Generation-3 authorized retry cell count mismatch"
        )

    if len(set(retry_cell_ids)) != len(retry_cell_ids):
        raise ValueError(
            "Generation-3 authorized retry universe contains duplicates"
        )

    if tuple(sorted(retry_cell_ids)) != retry_cell_ids:
        raise ValueError(
            "Generation-3 authorized retry universe is not canonical"
        )


def _verify_canonical_destination_binding() -> None:
    if (
        retry_execution.GENERATION3_RETRY_MANIFEST_PATH
        != GENERATION3_RETRY_MANIFEST_PATH
    ):
        raise ValueError(
            "Generation-3 retry manifest destination mismatch"
        )

    if (
        retry_execution.GENERATION3_RETRY_RESULT_PATH
        != GENERATION3_RETRY_RESULT_PATH
    ):
        raise ValueError(
            "Generation-3 retry result destination mismatch"
        )


def _verify_invocation_authority() -> None:
    _verify_transport_code_authority()
    _verify_retry_authority()
    _verify_exact_retry_universe()
    _verify_canonical_destination_binding()


def _execute_authorized_retry() -> None:
    execute_generation3_spread_acquisition_controlled_retry_v1()


def invoke_generation3_controlled_spread_retry_v1() -> None:
    """Invoke the exact frozen one-shot Generation-3 controlled retry."""
    manifest_path = _repository_path(
        GENERATION3_RETRY_MANIFEST_PATH
    )
    result_path = _repository_path(
        GENERATION3_RETRY_RESULT_PATH
    )

    # Fail before authority verification or network access if the
    # one-shot destination has already been consumed.
    if manifest_path.exists() or result_path.exists():
        raise RuntimeError(
            "retry destination already exists"
        )

    _verify_invocation_authority()

    _execute_authorized_retry()
