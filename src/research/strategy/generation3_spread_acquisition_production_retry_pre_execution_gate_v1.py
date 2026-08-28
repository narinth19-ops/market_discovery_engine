"""Generation-3 production retry pre-execution verification gate.

This module is verification-only.

Importing it performs no network access, creates no retry artifacts, and
does not execute the production retry.  The public gate verifies the exact
frozen code/scientific authority and confirms that the one-shot canonical
destinations remain unconsumed.
"""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

from .generation3_spread_acquisition_controlled_retry_execution_v1 import (
    execute_generation3_spread_acquisition_controlled_retry_v1,
)
from .generation3_spread_acquisition_production_retry_invocation_v1 import (
    _verify_invocation_authority as
    verify_generation3_spread_acquisition_production_retry_invocation_v1,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]

EXPECTED_GIT_COMMIT = (
    "4a307a39c08c9fff3831b26da7ac63d5bd756604"
)

EXPECTED_M157_SOURCE_SHA256 = (
    "69162cfd6be6d71cb523695c110568aadb352e8186776b02bc123c017d836a2b"
)

EXPECTED_M156_SOURCE_SHA256 = (
    "1d6aaa883c2c8e9fb8d0d86a5ec2f5dc6cdada908fe871de0e610cb938ccc06d"
)

EXPECTED_M154_AUTHORITY_IDENTITY = (
    "sha256:"
    "5ae6ec9a2a05b7dfdd2554fbd6b22a8399591bcd455c65d445fc7402ca8e5149"
)

EXPECTED_M152_MANIFEST_SHA256 = (
    "5d6ff98492e69deed1e265331bf4c2b16501707ff85842c095e8133b0c975cc7"
)

EXPECTED_RETRY_CELL_COUNT = 8907
EXPECTED_RETRY_ATTEMPTS = 4
EXPECTED_REQUEST_TIMEOUT_SECONDS = 45

AUTHORIZED_CELL_SCOPE = "EXACT_RETRY_UNIVERSE_ONLY"

GENERATION3_RETRY_MANIFEST_PATH = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/acquisition_manifest.jsonl"
)

GENERATION3_RETRY_RESULT_PATH = Path(
    "results/strategy_research/generation_3/"
    "155-generation-3-spread-acquisition-controlled-retry-execution-v1.json"
)

M156_SOURCE_PATH = Path(
    "src/research/strategy/"
    "generation3_spread_acquisition_controlled_retry_execution_v1.py"
)

M157_SOURCE_PATH = Path(
    "src/research/strategy/"
    "generation3_spread_acquisition_production_retry_invocation_v1.py"
)

M152_MANIFEST_PATH = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_v1/acquisition_manifest.jsonl"
)

REPRESENTATIVENESS_ASSESSMENT_AUTHORIZED = False
SPREAD_DISTRIBUTION_COMPUTATION_AUTHORIZED = False
ECONOMIC_EVALUATION_AUTHORIZED = False


def _repository_path(path: Path) -> Path:
    if path.is_absolute():
        return path
    return REPOSITORY_ROOT / path


def _sha256(path: Path) -> str:
    return hashlib.sha256(
        _repository_path(path).read_bytes()
    ).hexdigest()


def _current_git_commit() -> str:
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=REPOSITORY_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def verify_generation3_production_retry_pre_execution_gate_v1() -> None:
    """Verify exact frozen readiness without executing the retry."""

    manifest_path = _repository_path(
        GENERATION3_RETRY_MANIFEST_PATH
    )
    result_path = _repository_path(
        GENERATION3_RETRY_RESULT_PATH
    )

    # One-shot destinations must still be completely unconsumed.
    # This check occurs before any downstream authority verification.
    if manifest_path.exists() or result_path.exists():
        raise RuntimeError(
            "production retry destination already exists"
        )

    if _current_git_commit() != EXPECTED_GIT_COMMIT:
        raise ValueError(
            "production retry Git commit authority mismatch"
        )

    if _sha256(M156_SOURCE_PATH) != EXPECTED_M156_SOURCE_SHA256:
        raise ValueError(
            "M156 controlled retry transport SHA-256 mismatch"
        )

    if _sha256(M157_SOURCE_PATH) != EXPECTED_M157_SOURCE_SHA256:
        raise ValueError(
            "M157 production retry invocation SHA-256 mismatch"
        )

    if _sha256(M152_MANIFEST_PATH) != EXPECTED_M152_MANIFEST_SHA256:
        raise ValueError(
            "M152 acquisition manifest SHA-256 mismatch"
        )

    # M157 owns verification of the frozen M154 authority, exact 8,907-cell
    # universe, canonical destinations, transport authority and the
    # no-runtime-override / one-shot invocation contract.
    verify_generation3_spread_acquisition_production_retry_invocation_v1()

    # Deliberately no call to
    # execute_generation3_spread_acquisition_controlled_retry_v1().
    #
    # Passing this gate means READY FOR A SEPARATELY AUTHORIZED EXECUTION,
    # not that execution has occurred and not that scientific inference
    # is authorized.
