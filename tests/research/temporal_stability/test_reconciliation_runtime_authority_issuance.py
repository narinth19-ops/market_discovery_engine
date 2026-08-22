"""RED contract for reconciliation runtime authority issuance."""

from __future__ import annotations

import importlib
import inspect

import pytest


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_runtime_authority_issuance"
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"reconciliation runtime authority issuance missing: {error}"
        )


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == (
        "issue_reconciliation_runtime_authority",
    )


def test_issuance_has_exact_boundary() -> None:
    module = _module()

    signature = inspect.signature(
        module.issue_reconciliation_runtime_authority
    )

    assert tuple(signature.parameters) == (
        "request",
    )


def test_issuance_delegates_to_runtime_authority_boundary() -> None:
    source = inspect.getsource(_module())

    assert "build_runtime_observation_authority" in source


def test_issuance_does_not_build_authority_request() -> None:
    source = inspect.getsource(_module())

    assert "build_runtime_authority_request(" not in source
    assert (
        "build_reconciliation_runtime_authority_request("
        not in source
    )


def test_issuance_does_not_execute_reconciliation() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "execute_reconciliation_plan(",
        "execute_reconciliation_invocation(",
        "execute_primitive(",
    )

    assert all(token not in source for token in forbidden)


def test_issuance_does_not_construct_runtime_authority_directly() -> None:
    source = inspect.getsource(_module())

    assert "RuntimeObservationAuthority(" not in source


def test_issuance_rejects_non_runtime_authority_request() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.issue_reconciliation_runtime_authority(
            object()
        )


def test_issuance_forwards_exact_request_object(
    monkeypatch,
) -> None:
    module = _module()

    request = object.__new__(
        module.RuntimeAuthorityRequest
    )

    captured = {}

    sentinel = object()

    def fake_build_runtime_observation_authority(value):
        captured["request"] = value
        return sentinel

    monkeypatch.setattr(
        module,
        "build_runtime_observation_authority",
        fake_build_runtime_observation_authority,
    )

    result = module.issue_reconciliation_runtime_authority(
        request
    )

    assert captured["request"] is request
    assert result is sentinel
