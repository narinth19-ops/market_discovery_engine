from __future__ import annotations

import importlib
import inspect
from pathlib import Path

import pytest


MODULE = (
    "src.research.strategy."
    "generation3_spread_acquisition_production_retry_"
    "pre_execution_gate_v1"
)

EXPECTED_HEAD = (
    "4a307a39c08c9fff3831b26da7ac63d5bd756604"
)

EXPECTED_M157_SOURCE_SHA256 = (
    "69162cfd6be6d71cb523695c110568aadb352e8186776b02bc123c017d836a2b"
)

EXPECTED_M156_SOURCE_SHA256 = (
    "1d6aaa883c2c8e9fb8d0d86a5ec2f5dc6cdada908fe871de0e610cb938ccc06d"
)

EXPECTED_M154_AUTHORITY_IDENTITY = (
    "sha256:"
    "5ae6ec9a2a05b7dfdd2554fbd6b22a8399591bcd455c65d445fc7402ca8e5149"
)

EXPECTED_M152_MANIFEST_SHA256 = (
    "5d6ff98492e69deed1e265331bf4c2b16501707ff85842c095e8133b0c975cc7"
)

EXPECTED_RETRY_CELL_COUNT = 8907
EXPECTED_RETRY_ATTEMPTS = 4
EXPECTED_REQUEST_TIMEOUT_SECONDS = 45

EXPECTED_RETRY_MANIFEST = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/acquisition_manifest.jsonl"
)

EXPECTED_RETRY_RESULT = Path(
    "results/strategy_research/generation_3/"
    "155-generation-3-spread-acquisition-controlled-retry-execution-v1.json"
)


def _module():
    return importlib.import_module(MODULE)


def test_gate_surface_is_explicit_and_has_no_runtime_overrides():
    m = _module()

    signature = inspect.signature(
        m.verify_generation3_production_retry_pre_execution_gate_v1
    )

    assert tuple(signature.parameters) == ()


def test_gate_binds_exact_repository_and_code_authority():
    m = _module()

    assert m.EXPECTED_GIT_COMMIT == EXPECTED_HEAD
    assert (
        m.EXPECTED_M157_SOURCE_SHA256
        == EXPECTED_M157_SOURCE_SHA256
    )
    assert (
        m.EXPECTED_M156_SOURCE_SHA256
        == EXPECTED_M156_SOURCE_SHA256
    )


def test_gate_binds_exact_scientific_authority():
    m = _module()

    assert (
        m.EXPECTED_M154_AUTHORITY_IDENTITY
        == EXPECTED_M154_AUTHORITY_IDENTITY
    )
    assert (
        m.EXPECTED_M152_MANIFEST_SHA256
        == EXPECTED_M152_MANIFEST_SHA256
    )
    assert (
        m.EXPECTED_RETRY_CELL_COUNT
        == EXPECTED_RETRY_CELL_COUNT
    )
    assert (
        m.AUTHORIZED_CELL_SCOPE
        == "EXACT_RETRY_UNIVERSE_ONLY"
    )


def test_gate_binds_frozen_transport_policy():
    m = _module()

    assert (
        m.EXPECTED_RETRY_ATTEMPTS
        == EXPECTED_RETRY_ATTEMPTS
    )
    assert (
        m.EXPECTED_REQUEST_TIMEOUT_SECONDS
        == EXPECTED_REQUEST_TIMEOUT_SECONDS
    )


def test_gate_binds_canonical_destinations():
    m = _module()

    assert (
        m.GENERATION3_RETRY_MANIFEST_PATH
        == EXPECTED_RETRY_MANIFEST
    )
    assert (
        m.GENERATION3_RETRY_RESULT_PATH
        == EXPECTED_RETRY_RESULT
    )


def test_gate_does_not_authorize_inference():
    m = _module()

    assert m.REPRESENTATIVENESS_ASSESSMENT_AUTHORIZED is False
    assert m.SPREAD_DISTRIBUTION_COMPUTATION_AUTHORIZED is False
    assert m.ECONOMIC_EVALUATION_AUTHORIZED is False


def test_gate_verification_does_not_delegate_to_execution(
    monkeypatch,
):
    m = _module()

    called = False

    def forbidden_execution():
        nonlocal called
        called = True
        pytest.fail(
            "pre-execution gate must not execute production retry"
        )

    monkeypatch.setattr(
        m,
        "execute_generation3_spread_acquisition_controlled_retry_v1",
        forbidden_execution,
    )

    m.verify_generation3_production_retry_pre_execution_gate_v1()

    assert called is False


def test_gate_rejects_existing_manifest_before_any_execution(
    monkeypatch,
    tmp_path,
):
    m = _module()

    manifest = tmp_path / "acquisition_manifest.jsonl"
    result = tmp_path / "result.json"

    manifest.write_text("already consumed\n", encoding="utf-8")

    monkeypatch.setattr(
        m,
        "_repository_path",
        lambda path: (
            manifest
            if path == m.GENERATION3_RETRY_MANIFEST_PATH
            else result
            if path == m.GENERATION3_RETRY_RESULT_PATH
            else m.REPOSITORY_ROOT / path
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="destination",
    ):
        m.verify_generation3_production_retry_pre_execution_gate_v1()


def test_gate_rejects_existing_result_before_any_execution(
    monkeypatch,
    tmp_path,
):
    m = _module()

    manifest = tmp_path / "acquisition_manifest.jsonl"
    result = tmp_path / "result.json"

    result.write_text("{}\n", encoding="utf-8")

    monkeypatch.setattr(
        m,
        "_repository_path",
        lambda path: (
            manifest
            if path == m.GENERATION3_RETRY_MANIFEST_PATH
            else result
            if path == m.GENERATION3_RETRY_RESULT_PATH
            else m.REPOSITORY_ROOT / path
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="destination",
    ):
        m.verify_generation3_production_retry_pre_execution_gate_v1()


def test_gate_verifies_m157_invocation_authority_before_success(
    monkeypatch,
):
    m = _module()

    observed = []

    def verify():
        observed.append("m157")

    monkeypatch.setattr(
        m,
        "verify_generation3_spread_acquisition_production_retry_invocation_v1",
        verify,
    )

    m.verify_generation3_production_retry_pre_execution_gate_v1()

    assert observed == ["m157"]


def test_gate_fails_closed_when_m157_authority_fails(
    monkeypatch,
):
    m = _module()

    def fail():
        raise ValueError("authority mismatch")

    monkeypatch.setattr(
        m,
        "verify_generation3_spread_acquisition_production_retry_invocation_v1",
        fail,
    )

    with pytest.raises(
        ValueError,
        match="authority mismatch",
    ):
        m.verify_generation3_production_retry_pre_execution_gate_v1()


def test_module_import_has_no_execution_side_effects():
    assert not EXPECTED_RETRY_MANIFEST.exists()
    assert not EXPECTED_RETRY_RESULT.exists()

    _module()

    assert not EXPECTED_RETRY_MANIFEST.exists()
    assert not EXPECTED_RETRY_RESULT.exists()
