"""Handoff from reconciliation runtime observations to validated pair."""

from __future__ import annotations

from .runtime_observations import (
    RuntimePackageObservation,
    ValidatedRuntimeObservationPair,
    validate_independent_runtime_observation_pair,
)

__all__ = (
    "build_reconciliation_runtime_observation_pair",
)


def build_reconciliation_runtime_observation_pair(
    baseline: RuntimePackageObservation,
    independent_rerun: RuntimePackageObservation,
) -> ValidatedRuntimeObservationPair:
    if type(baseline) is not RuntimePackageObservation:
        raise TypeError(
            "baseline must be an exact RuntimePackageObservation"
        )
    if type(independent_rerun) is not RuntimePackageObservation:
        raise TypeError(
            "independent_rerun must be an exact RuntimePackageObservation"
        )

    return validate_independent_runtime_observation_pair(
        baseline,
        independent_rerun,
    )
