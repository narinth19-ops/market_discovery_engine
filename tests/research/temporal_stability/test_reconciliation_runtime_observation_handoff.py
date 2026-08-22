"""RED contract for reconciliation runtime observation handoff."""

from __future__ import annotations

import importlib
import inspect
from pathlib import Path

import pytest


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_runtime_observation_handoff"
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"reconciliation runtime observation handoff missing: {error}"
        )


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == (
        "build_reconciliation_runtime_observation",
    )


def test_handoff_has_exact_boundary() -> None:
    module = _module()

    signature = inspect.signature(
        module.build_reconciliation_runtime_observation
    )

    assert tuple(signature.parameters) == (
        "source_id",
        "authority",
        "package_root",
    )


def test_handoff_delegates_to_runtime_observation_builder() -> None:
    source = inspect.getsource(_module())

    assert "build_runtime_package_observation" in source


def test_handoff_does_not_own_filesystem_acquisition() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "_snapshot_root_metadata(",
        "_acquire_tree_pass(",
        "_read_file_evidence(",
        "hashlib.sha256(",
        "os.scandir(",
    )

    assert all(token not in source for token in forbidden)


def test_handoff_does_not_issue_runtime_authority() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "issue_reconciliation_runtime_authority(",
        "build_runtime_observation_authority(",
        "issue_runtime_authority(",
    )

    assert all(token not in source for token in forbidden)


def test_handoff_does_not_execute_reconciliation() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "execute_reconciliation_plan(",
        "execute_reconciliation_invocation(",
        "execute_primitive(",
    )

    assert all(token not in source for token in forbidden)


def test_handoff_does_not_construct_observation_directly() -> None:
    source = inspect.getsource(_module())

    assert "RuntimePackageObservation(" not in source
    assert "PackageTreeEntry(" not in source


def test_handoff_rejects_non_runtime_authority() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.build_reconciliation_runtime_observation(
            "S08",
            object(),
            Path("."),
        )


def test_handoff_rejects_non_path_package_root() -> None:
    module = _module()

    authority = object.__new__(
        module.RuntimeObservationAuthority
    )

    with pytest.raises(TypeError):
        module.build_reconciliation_runtime_observation(
            "S08",
            authority,
            ".",
        )


def test_handoff_forwards_exact_builder_inputs(
    monkeypatch,
) -> None:
    module = _module()

    authority = object.__new__(
        module.RuntimeObservationAuthority
    )
    package_root = Path("/tmp/runtime-package")

    captured = {}
    sentinel = object()

    def fake_build_runtime_package_observation(
        source_id,
        received_authority,
        received_package_root,
    ):
        captured["source_id"] = source_id
        captured["authority"] = received_authority
        captured["package_root"] = received_package_root
        return sentinel

    monkeypatch.setattr(
        module,
        "build_runtime_package_observation",
        fake_build_runtime_package_observation,
    )

    result = module.build_reconciliation_runtime_observation(
        "S08",
        authority,
        package_root,
    )

    assert captured["source_id"] == "S08"
    assert captured["authority"] is authority
    assert captured["package_root"] is package_root
    assert result is sentinel
