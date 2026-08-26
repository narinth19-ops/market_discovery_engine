from __future__ import annotations

import re

from .phase4_entry_identity import (
    compute_phase4_entry_identity,
)


_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def verify_phase4_entry_identity(
    *,
    phase3b_closure_manifest_identity: str,
    expected_identity: str,
) -> bool:
    if (
        not isinstance(expected_identity, str)
        or _SHA256_RE.fullmatch(expected_identity) is None
    ):
        return False

    try:
        observed = compute_phase4_entry_identity(
            phase3b_closure_manifest_identity=(
                phase3b_closure_manifest_identity
            ),
        )
    except (TypeError, ValueError):
        return False

    return observed == expected_identity
