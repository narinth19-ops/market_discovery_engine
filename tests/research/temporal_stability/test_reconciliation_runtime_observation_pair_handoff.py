"""RED contract for reconciliation runtime observation pair handoff."""

from __future__ import annotations

import importlib
import inspect

import pytest

from src.research.temporal_stability.runtime_observations import (
    RuntimePackageObservation,
    ValidatedRuntimeObservationPair,
)

MODULE = (
    "src.research.temporal_stability."
    "reconciliation_runtime_observation_pair_handoff"
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"reconciliation runtime observation pair handoff missing: {error}"
        )


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == (
        "build_reconciliation_runtime_observation_pair",
    )


def test_handoff_has_exact_boundary() -> None:
    module = _module()

    signature = inspect.signature(
        module.build_reconciliation_runtime_observation_pair
    )

    assert tuple(signature.parameters) == (
        "baseline",
        "independent_rerun",
    )

    assert signature.parameters["baseline"].annotation in (
        RuntimePackageObservation,
        "RuntimePackageObservation",
    )
    assert signature.parameters["independent_rerun"].annotation in (
        RuntimePackageObservation,
        "RuntimePackageObservation",
    )
    assert signature.return_annotation in (
        ValidatedRuntimeObservationPair,
        "ValidatedRuntimeObservationPair",
    )


def test_handoff_delegates_to_pair_validator() -> None:
    source = inspect.getsource(_module())

    assert "validate_independent_runtime_observation_pair" in source


def test_handoff_does_not_build_runtime_observation() -> None:
    source = inspect.getsource(_module())

    assert "build_runtime_package_observation(" not in source
    assert "build_reconciliation_runtime_observation(" not in source


def test_handoff_does_not_issue_runtime_authority() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "issue_reconciliation_runtime_authority(",
        "build_runtime_observation_authority(",
        "issue_runtime_authority(",
    )

    for value in forbidden:
        assert value not in source


def test_handoff_does_not_supply_reconciliation_input() -> None:
    source = inspect.getsource(_module())

    assert "supply_validated_runtime_observation_pair(" not in source
    assert "VerifiedRuntimeInputSupply(" not in source


def test_handoff_does_not_execute_reconciliation() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "execute_reconciliation_plan(",
        "execute_reconciliation_invocation(",
    )

    for value in forbidden:
        assert value not in source


def test_handoff_does_not_construct_pair_directly() -> None:
    source = inspect.getsource(_module())

    assert "ValidatedRuntimeObservationPair(" not in source


def test_handoff_rejects_non_runtime_observations() -> None:
    module = _module()

    with pytest.raises(
        TypeError,
        match="baseline must be an exact RuntimePackageObservation",
    ):
        module.build_reconciliation_runtime_observation_pair(
            object(),
            object(),
        )


def test_handoff_forwards_exact_pair_members(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    baseline = object.__new__(RuntimePackageObservation)
    independent_rerun = object.__new__(RuntimePackageObservation)
    sentinel = object()

    calls: list[tuple[object, object]] = []

    def fake_validate(
        first: RuntimePackageObservation,
        second: RuntimePackageObservation,
    ):
        calls.append((first, second))
        return sentinel

    monkeypatch.setattr(
        module,
        "validate_independent_runtime_observation_pair",
        fake_validate,
    )

    result = module.build_reconciliation_runtime_observation_pair(
        baseline,
        independent_rerun,
    )

    assert result is sentinel
    assert calls == [(baseline, independent_rerun)]
