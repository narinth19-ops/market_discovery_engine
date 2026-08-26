from __future__ import annotations

import hashlib
import json
import re


_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
_CONTRACT_VERSION = 1
_NAMESPACE = "MDE_PHASE3B_EVIDENCE_ASSEMBLY_IDENTITY_V1"


def _require_sha256(value: str) -> str:
    if (
        not isinstance(value, str)
        or _SHA256_RE.fullmatch(value) is None
    ):
        raise ValueError(
            "identity must be sha256:<64 lowercase hex>"
        )
    return value


def compute_phase3b_evidence_assembly_identity(
    *,
    execution_identity: str,
    canonical_pattern_identity: str,
    cluster_identity: str,
    stability_identity: str,
    survival_identity: str,
) -> str:
    document = {
        "canonical_pattern_identity": _require_sha256(
            canonical_pattern_identity
        ),
        "cluster_identity": _require_sha256(
            cluster_identity
        ),
        "contract_version": _CONTRACT_VERSION,
        "execution_identity": _require_sha256(
            execution_identity
        ),
        "namespace": _NAMESPACE,
        "stability_identity": _require_sha256(
            stability_identity
        ),
        "survival_identity": _require_sha256(
            survival_identity
        ),
    }

    encoded = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()
