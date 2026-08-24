"""Verifier boundary for Phase-3 robustness execution handoff."""

from __future__ import annotations

import re

from .phase3_robustness_execution_handoff import (
    Phase3RobustnessExecutionRequest,
)


_SHA256_PATTERN = re.compile(
    r"^sha256:[0-9a-f]{64}$"
)


def _is_sha256_identity(value: object) -> bool:
    return (
        isinstance(value, str)
        and _SHA256_PATTERN.fullmatch(value) is not None
    )


def verify_phase3_robustness_execution_request(
    request: object,
) -> bool:
    if not isinstance(
        request,
        Phase3RobustnessExecutionRequest,
    ):
        return False

    return (
        _is_sha256_identity(request.result_identity)
        and _is_sha256_identity(request.artifact_identity)
    )
