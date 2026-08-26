from __future__ import annotations

import hashlib
import json
import re


_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
_CONTRACT_VERSION = 1
_NAMESPACE = "MDE_PHASE3B_ATTESTATION_CLOSURE_IDENTITY_V1"


def _require_sha256(value: str) -> str:
    if (
        not isinstance(value, str)
        or _SHA256_RE.fullmatch(value) is None
    ):
        raise ValueError(
            "identity must be sha256:<64 lowercase hex>"
        )
    return value


def compute_phase3b_attestation_closure_identity(
    *,
    release_verification_identity: str,
) -> str:
    document = {
        "contract_version": _CONTRACT_VERSION,
        "namespace": _NAMESPACE,
        "release_verification_identity": _require_sha256(
            release_verification_identity
        ),
    }

    encoded = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()
