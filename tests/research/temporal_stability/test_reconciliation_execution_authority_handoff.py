"""RED contract for verified reconciliation execution authority handoff."""

from __future__ import annotations

import importlib
import inspect

import pytest


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_authority_handoff"
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"reconciliation execution authority handoff missing: {error}"
        )


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == (
        "build_reconciliation_runtime_authority_request",
    )


def test_handoff_has_exact_boundary() -> None:
    module = _module()

    signature = inspect.signature(
        module.build_reconciliation_runtime_authority_request
    )

    assert tuple(signature.parameters) == (
        "receipt",
        "source_id",
        "scientific_run_identity",
        "implementation_identity",
        "package_instance_identity",
        "generation_provenance_identity",
        "frozen_input_identities",
        "operational_root_fingerprint",
        "requested_inventory",
    )


def test_handoff_verifies_runtime_receipt_first() -> None:
    source = inspect.getsource(_module())

    assert (
        "verify_reconciliation_execution_runtime_receipt"
        in source
    )


def test_handoff_delegates_request_construction_to_authority_boundary() -> None:
    source = inspect.getsource(_module())

    assert "build_runtime_authority_request" in source


def test_handoff_does_not_execute_reconciliation() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "execute_reconciliation_plan(",
        "execute_reconciliation_invocation(",
        "execute_primitive(",
    )

    assert all(token not in source for token in forbidden)


def test_handoff_does_not_issue_runtime_authority() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "issue_runtime_authority(",
        "build_runtime_observation_authority(",
        "RuntimeObservationAuthority(",
    )

    assert all(token not in source for token in forbidden)


def test_handoff_rejects_non_runtime_receipt() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.build_reconciliation_runtime_authority_request(
            object(),
            source_id="S08",
            scientific_run_identity="sha256:" + "1" * 64,
            implementation_identity="sha256:" + "2" * 64,
            package_instance_identity="sha256:" + "3" * 64,
            generation_provenance_identity="sha256:" + "4" * 64,
            frozen_input_identities=("sha256:" + "5" * 64,),
            operational_root_fingerprint="root",
            requested_inventory=("artifact",),
        )


def test_handoff_binds_request_to_verified_receipt_execution_identity(
    monkeypatch,
) -> None:
    module = _module()

    receipt = object.__new__(
        module.ReconciliationExecutionRuntimeReceipt
    )

    execution_identity = "sha256:" + "e" * 64

    object.__setattr__(
        receipt,
        "plan_identity",
        "sha256:" + "a" * 64,
    )
    object.__setattr__(
        receipt,
        "readiness_identity",
        "sha256:" + "b" * 64,
    )
    object.__setattr__(
        receipt,
        "executed_node_count",
        0,
    )
    object.__setattr__(
        receipt,
        "node_execution_packages",
        (),
    )
    object.__setattr__(
        receipt,
        "output_bindings",
        (),
    )
    object.__setattr__(
        receipt,
        "execution_identity",
        execution_identity,
    )

    monkeypatch.setattr(
        module,
        "verify_reconciliation_execution_runtime_receipt",
        lambda value: value,
    )

    captured = {}

    def fake_build_runtime_authority_request(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(
        module,
        "build_runtime_authority_request",
        fake_build_runtime_authority_request,
    )

    result = module.build_reconciliation_runtime_authority_request(
        receipt,
        source_id="S08",
        scientific_run_identity="sha256:" + "1" * 64,
        implementation_identity="sha256:" + "2" * 64,
        package_instance_identity="sha256:" + "3" * 64,
        generation_provenance_identity="sha256:" + "4" * 64,
        frozen_input_identities=("sha256:" + "5" * 64,),
        operational_root_fingerprint="root",
        requested_inventory=("artifact",),
    )

    assert captured["execution_identity"] == execution_identity
    assert result is not None
