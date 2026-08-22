"""Issuance boundary from reconciliation runtime request to observation authority."""

from __future__ import annotations

from .runtime_observation_authority import (
    RuntimeAuthorityRequest,
    build_runtime_observation_authority,
)
from .runtime_observations import (
    RuntimeObservationAuthority,
)

__all__ = (
    "issue_reconciliation_runtime_authority",
)


def issue_reconciliation_runtime_authority(
    request: RuntimeAuthorityRequest,
) -> RuntimeObservationAuthority:
    if type(request) is not RuntimeAuthorityRequest:
        raise TypeError(
            "request must be an exact RuntimeAuthorityRequest"
        )

    return build_runtime_observation_authority(
        request
    )
