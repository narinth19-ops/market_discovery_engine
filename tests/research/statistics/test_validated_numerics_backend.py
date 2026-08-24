from __future__ import annotations

from dataclasses import FrozenInstanceError
import importlib
from types import SimpleNamespace

import pytest

from src.research.statistics.validated_numerics_backend import (
    REQUIRED_CAPABILITIES,
    ValidatedNumericsBackendError,
    inspect_validated_numerics_backend,
)


def test_accepts_pinned_backend_and_exposes_identity_facts() -> None:
    facts = inspect_validated_numerics_backend()

    assert facts.backend_name == "python-flint"
    assert facts.python_flint_version == "0.9.0"
    assert facts.flint_version == "3.6.0"
    assert facts.python_version_contract == "CPython 3.12"
    assert facts.platform_contract == "macOS-arm64"
    assert facts.capability_contract_version == "ADR0005_D37_ARB_V1"
    assert facts.capabilities == REQUIRED_CAPABILITIES


def test_backend_facts_are_frozen() -> None:
    facts = inspect_validated_numerics_backend()

    with pytest.raises(FrozenInstanceError):
        facts.flint_version = "substituted"  # type: ignore[misc]


def test_repeated_backend_inspection_is_deterministic() -> None:
    assert (
        inspect_validated_numerics_backend()
        == inspect_validated_numerics_backend()
    )


def test_missing_python_flint_is_rejected() -> None:
    def missing_loader(name: str) -> object:
        raise ModuleNotFoundError(name)

    with pytest.raises(
        ValidatedNumericsBackendError,
        match="python-flint is required",
    ):
        inspect_validated_numerics_backend(
            module_loader=missing_loader,
        )


def test_wrong_python_flint_version_is_rejected() -> None:
    with pytest.raises(
        ValidatedNumericsBackendError,
        match="python-flint version must be 0.9.0",
    ):
        inspect_validated_numerics_backend(
            distribution_version=lambda _: "0.8.0",
        )


def test_missing_required_capability_is_rejected() -> None:
    actual = importlib.import_module("flint")
    incomplete_acb = SimpleNamespace()
    incomplete = SimpleNamespace(
        __version__="0.9.0",
        __FLINT_VERSION__="3.6.0",
        arb=actual.arb,
        acb=incomplete_acb,
        ctx=actual.ctx,
    )

    with pytest.raises(
        ValidatedNumericsBackendError,
        match="validated integration capability is required",
    ):
        inspect_validated_numerics_backend(
            module_loader=lambda _: incomplete,
        )


def test_arbitrary_precision_capability_is_verified() -> None:
    facts = inspect_validated_numerics_backend()

    assert "arbitrary_precision" in facts.capabilities


def test_ball_radius_capability_is_verified() -> None:
    facts = inspect_validated_numerics_backend()

    assert "observable_ball_radius" in facts.capabilities


def test_validated_integration_primitive_is_verified() -> None:
    facts = inspect_validated_numerics_backend()

    assert "acb_integral_analytic_callback" in facts.capabilities


def test_scipy_cannot_bypass_authoritative_backend_gate() -> None:
    scipy = importlib.import_module("scipy")

    with pytest.raises(ValidatedNumericsBackendError):
        inspect_validated_numerics_backend(
            module_loader=lambda _: scipy,
            distribution_version=lambda _: "0.9.0",
        )
