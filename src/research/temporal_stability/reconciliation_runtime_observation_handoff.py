"""Handoff from reconciliation runtime authority to package observation."""

from __future__ import annotations

from pathlib import Path

from .runtime_observations import (
    RuntimeObservationAuthority,
    RuntimePackageObservation,
    build_runtime_package_observation,
)

__all__ = (
    "build_reconciliation_runtime_observation",
)


def build_reconciliation_runtime_observation(
    source_id: str,
    authority: RuntimeObservationAuthority,
    package_root: Path,
) -> RuntimePackageObservation:
    if type(source_id) is not str or not source_id:
        raise TypeError(
            "source_id must be a nonempty exact string"
        )

    if type(authority) is not RuntimeObservationAuthority:
        raise TypeError(
            "authority must be an exact RuntimeObservationAuthority"
        )

    if not isinstance(package_root, Path):
        raise TypeError(
            "package_root must be a pathlib.Path"
        )

    return build_runtime_package_observation(
        source_id,
        authority,
        package_root,
    )
