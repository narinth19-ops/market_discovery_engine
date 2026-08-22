"""Handoff from validated reconciliation runtime pair to input supply."""

from __future__ import annotations

from .attested_reconciliation_execution_plan import (
    AttestedReconciliationExecutionPlan,
)
from .reconciliation_runtime_input_supply import (
    VerifiedRuntimeInputSupply,
    supply_validated_runtime_observation_pair,
)
from .runtime_observations import (
    ValidatedRuntimeObservationPair,
)

__all__ = (
    "supply_reconciliation_runtime_observation_pair",
)


def supply_reconciliation_runtime_observation_pair(
    plan: AttestedReconciliationExecutionPlan,
    reconciliation_id: str,
    consumer_node_id: str,
    input_ordinal: int,
    pair: ValidatedRuntimeObservationPair,
) -> VerifiedRuntimeInputSupply:
    if type(pair) is not ValidatedRuntimeObservationPair:
        raise TypeError(
            "pair must be an exact ValidatedRuntimeObservationPair"
        )
    if type(plan) is not AttestedReconciliationExecutionPlan:
        raise TypeError(
            "plan must be an exact AttestedReconciliationExecutionPlan"
        )
    if type(reconciliation_id) is not str or not reconciliation_id:
        raise TypeError(
            "reconciliation_id must be a nonempty exact string"
        )
    if type(consumer_node_id) is not str or not consumer_node_id:
        raise TypeError(
            "consumer_node_id must be a nonempty exact string"
        )
    if type(input_ordinal) is not int or input_ordinal <= 0:
        raise ValueError(
            "input_ordinal must be a positive exact integer"
        )

    return supply_validated_runtime_observation_pair(
        plan=plan,
        reconciliation_id=reconciliation_id,
        consumer_node_id=consumer_node_id,
        input_ordinal=input_ordinal,
        pair=pair,
    )
