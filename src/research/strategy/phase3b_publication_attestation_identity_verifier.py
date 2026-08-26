from __future__ import annotations

import re

from .phase3b_publication_attestation_identity import (
    compute_phase3b_publication_attestation_identity,
)


_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def verify_phase3b_publication_attestation_identity(
    *,
    publication_package_identity: str,
    expected_identity: str,
) -> bool:
    if (
        not isinstance(expected_identity, str)
        or _SHA256_RE.fullmatch(expected_identity) is None
    ):
        return False

    try:
        observed = compute_phase3b_publication_attestation_identity(
            publication_package_identity=publication_package_identity,
        )
    except (TypeError, ValueError):
        return False

    return observed == expected_identity
