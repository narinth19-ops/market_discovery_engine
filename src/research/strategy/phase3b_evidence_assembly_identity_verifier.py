from __future__ import annotations

import re

from .phase3b_evidence_assembly_identity import (
    compute_phase3b_evidence_assembly_identity,
)


_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def verify_phase3b_evidence_assembly_identity(
    *,
    execution_identity: str,
    canonical_pattern_identity: str,
    cluster_identity: str,
    stability_identity: str,
    survival_identity: str,
    expected_identity: str,
) -> bool:
    if (
        not isinstance(expected_identity, str)
        or _SHA256_RE.fullmatch(expected_identity) is None
    ):
        return False

    try:
        observed = compute_phase3b_evidence_assembly_identity(
            execution_identity=execution_identity,
            canonical_pattern_identity=canonical_pattern_identity,
            cluster_identity=cluster_identity,
            stability_identity=stability_identity,
            survival_identity=survival_identity,
        )
    except (TypeError, ValueError):
        return False

    return observed == expected_identity
