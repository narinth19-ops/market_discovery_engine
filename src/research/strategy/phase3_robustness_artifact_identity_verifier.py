from __future__ import annotations

import re

from .phase3_robustness_artifact_identity import (
    compute_phase3_robustness_artifact_identity,
)


_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def verify_phase3_robustness_artifact_identity(
    artifacts: tuple[tuple[str, bytes], ...],
    expected_identity: str,
) -> bool:
    if (
        not isinstance(expected_identity, str)
        or _SHA256_RE.fullmatch(expected_identity) is None
    ):
        return False

    try:
        observed_identity = (
            compute_phase3_robustness_artifact_identity(
                artifacts
            )
        )
    except (TypeError, ValueError):
        return False

    return observed_identity == expected_identity
