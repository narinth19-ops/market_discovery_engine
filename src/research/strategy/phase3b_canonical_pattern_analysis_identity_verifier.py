from __future__ import annotations

import re

from .phase3b_canonical_pattern_analysis_identity import (
    compute_phase3b_canonical_pattern_analysis_identity,
)


_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def verify_phase3b_canonical_pattern_analysis_identity(
    *,
    phase3_batch_result_identity: str,
    pattern_identity: str,
    cluster_identity: str,
    expected_identity: str,
) -> bool:
    if (
        not isinstance(expected_identity, str)
        or _SHA256_RE.fullmatch(expected_identity) is None
    ):
        return False

    try:
        observed = compute_phase3b_canonical_pattern_analysis_identity(
            phase3_batch_result_identity=phase3_batch_result_identity,
            pattern_identity=pattern_identity,
            cluster_identity=cluster_identity,
        )
    except (TypeError, ValueError):
        return False

    return observed == expected_identity
