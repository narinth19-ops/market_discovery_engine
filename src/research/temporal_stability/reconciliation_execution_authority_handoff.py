"""Handoff from verified reconciliation execution to runtime authority request."""

from __future__ import annotations

from .reconciliation_execution_runtime import (
    ReconciliationExecutionRuntimeReceipt,
)
from .reconciliation_execution_runtime_verifier import (
    verify_reconciliation_execution_runtime_receipt,
)
from .runtime_observation_authority import (
    RuntimeAuthorityRequest,
    build_runtime_authority_request,
)

__all__ = (
    "build_reconciliation_runtime_authority_request",
)


def build_reconciliation_runtime_authority_request(
    receipt: ReconciliationExecutionRuntimeReceipt,
    source_id: str,
    scientific_run_identity: str,
    implementation_identity: str,
    package_instance_identity: str,
    generation_provenance_identity: str,
    frozen_input_identities: tuple[str, ...],
    operational_root_fingerprint: str,
    requested_inventory: tuple[str, ...],
) -> RuntimeAuthorityRequest:
    if type(receipt) is not ReconciliationExecutionRuntimeReceipt:
        raise TypeError(
            "receipt must be an exact ReconciliationExecutionRuntimeReceipt"
        )

    verified = verify_reconciliation_execution_runtime_receipt(
        receipt
    )

    return build_runtime_authority_request(
        source_id=source_id,
        execution_identity=verified.execution_identity,
        scientific_run_identity=scientific_run_identity,
        implementation_identity=implementation_identity,
        package_instance_identity=package_instance_identity,
        generation_provenance_identity=generation_provenance_identity,
        frozen_input_identities=frozen_input_identities,
        operational_root_fingerprint=operational_root_fingerprint,
        requested_inventory=requested_inventory,
    )
