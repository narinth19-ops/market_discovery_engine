"""Semantic contract for verified reconciliation execution authority binding."""

from __future__ import annotations

import importlib

import pytest


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_authority_handoff"
)


def _module():
    return importlib.import_module(MODULE)


def _receipt(module, execution_identity: str):
    receipt = object.__new__(
        module.ReconciliationExecutionRuntimeReceipt
    )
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
    return receipt


def _call(module, receipt):
    return module.build_reconciliation_runtime_authority_request(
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


def test_invalid_runtime_receipt_cannot_reach_authority_request_builder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    receipt = _receipt(
        module,
        "sha256:" + "e" * 64,
    )

    observed = {"builder_called": False}

    def reject(value):
        assert value is receipt
        raise ValueError("invalid verified runtime receipt")

    def forbidden_builder(**kwargs):
        observed["builder_called"] = True
        raise AssertionError(
            "authority request builder must not run after verification failure"
        )

    monkeypatch.setattr(
        module,
        "verify_reconciliation_execution_runtime_receipt",
        reject,
    )
    monkeypatch.setattr(
        module,
        "build_runtime_authority_request",
        forbidden_builder,
    )

    with pytest.raises(
        ValueError,
        match="invalid verified runtime receipt",
    ):
        _call(module, receipt)

    assert observed["builder_called"] is False


def test_authority_request_uses_verified_receipt_execution_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    original = _receipt(
        module,
        "sha256:" + "c" * 64,
    )
    verified = _receipt(
        module,
        "sha256:" + "d" * 64,
    )

    captured: dict[str, object] = {}

    def verify(value):
        assert value is original
        return verified

    def capture_builder(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(
        module,
        "verify_reconciliation_execution_runtime_receipt",
        verify,
    )
    monkeypatch.setattr(
        module,
        "build_runtime_authority_request",
        capture_builder,
    )

    result = _call(module, original)

    assert result is not None
    assert (
        captured["execution_identity"]
        == verified.execution_identity
    )
    assert (
        captured["execution_identity"]
        != original.execution_identity
    )


def test_execution_identity_is_not_public_handoff_input() -> None:
    module = _module()

    parameters = (
        module.build_reconciliation_runtime_authority_request
        .__annotations__
    )

    assert "execution_identity" not in parameters


def test_handoff_passes_execution_identity_exactly_once_to_request_builder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    execution_identity = "sha256:" + "e" * 64
    receipt = _receipt(module, execution_identity)

    captured: dict[str, object] = {}

    monkeypatch.setattr(
        module,
        "verify_reconciliation_execution_runtime_receipt",
        lambda value: value,
    )

    def capture_builder(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(
        module,
        "build_runtime_authority_request",
        capture_builder,
    )

    _call(module, receipt)

    assert captured["execution_identity"] == execution_identity
    assert tuple(
        key
        for key in captured
        if key == "execution_identity"
    ) == ("execution_identity",)
