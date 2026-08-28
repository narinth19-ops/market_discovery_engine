import importlib
import inspect
from pathlib import Path

import pytest


MODULE = (
    "src.research.strategy."
    "generation3_spread_acquisition_production_retry_invocation_v1"
)

EXPECTED_COMMIT = (
    "1c02a78379abcdb8e4c9ff5ae576c793fc5611a4"
)

EXPECTED_TRANSPORT_SOURCE_SHA256 = (
    "1d6aaa883c2c8e9fb8d0d86a5ec2f5dc6cdada908fe871de0e610cb938ccc06d"
)

EXPECTED_M154_AUTHORITY_IDENTITY = (
    "sha256:"
    "5ae6ec9a2a05b7dfdd2554fbd6b22a8399591bcd455c65d445fc7402ca8e5149"
)

EXPECTED_RETRY_CELL_COUNT = 8907

RETRY_MANIFEST = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/acquisition_manifest.jsonl"
)

RETRY_RESULT = Path(
    "results/strategy_research/generation_3/"
    "155-generation-3-spread-acquisition-controlled-retry-execution-v1.json"
)


def _module():
    return importlib.import_module(MODULE)


def test_invocation_surface_is_explicit_and_has_no_runtime_overrides():
    m = _module()

    fn = m.invoke_generation3_controlled_spread_retry_v1

    assert inspect.signature(fn) == inspect.Signature(
        parameters=[],
        return_annotation="None",
    )


def test_invocation_binds_exact_transport_code_authority():
    m = _module()

    assert m.GENERATION3_RETRY_TRANSPORT_GIT_COMMIT == EXPECTED_COMMIT
    assert (
        m.GENERATION3_RETRY_TRANSPORT_SOURCE_SHA256
        == EXPECTED_TRANSPORT_SOURCE_SHA256
    )


def test_invocation_binds_exact_m154_authority_and_retry_universe():
    m = _module()

    assert (
        m.GENERATION3_RETRY_AUTHORITY_IDENTITY
        == EXPECTED_M154_AUTHORITY_IDENTITY
    )

    assert m.GENERATION3_AUTHORIZED_RETRY_CELL_COUNT == EXPECTED_RETRY_CELL_COUNT
    assert m.GENERATION3_AUTHORIZED_CELL_SCOPE == "EXACT_RETRY_UNIVERSE_ONLY"


def test_invocation_binds_canonical_destinations():
    m = _module()

    assert m.GENERATION3_RETRY_MANIFEST_PATH == RETRY_MANIFEST
    assert m.GENERATION3_RETRY_RESULT_PATH == RETRY_RESULT


def test_invocation_does_not_authorize_inference():
    m = _module()

    assert m.GENERATION3_REPRESENTATIVENESS_ASSESSMENT_AUTHORIZED is False
    assert m.GENERATION3_SPREAD_DISTRIBUTION_COMPUTATION_AUTHORIZED is False
    assert m.GENERATION3_ECONOMIC_EVALUATION_AUTHORIZED is False


def test_module_import_has_no_network_or_output_side_effects():
    assert not RETRY_MANIFEST.exists()
    assert not RETRY_RESULT.exists()

    _module()

    assert not RETRY_MANIFEST.exists()
    assert not RETRY_RESULT.exists()


def test_existing_destination_blocks_before_execution(monkeypatch, tmp_path):
    m = _module()

    retry_manifest = tmp_path / "retry.jsonl"
    retry_result = tmp_path / "retry-result.json"

    retry_manifest.write_text("{}\n")

    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_MANIFEST_PATH",
        retry_manifest,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RESULT_PATH",
        retry_result,
    )

    called = []

    monkeypatch.setattr(
        m,
        "_verify_invocation_authority",
        lambda: called.append("verify"),
    )

    monkeypatch.setattr(
        m,
        "_execute_authorized_retry",
        lambda: pytest.fail(
            "execution must not be reached"
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="retry destination already exists",
    ):
        m.invoke_generation3_controlled_spread_retry_v1()

    assert called == []


def test_invocation_verifies_authority_before_execution(monkeypatch, tmp_path):
    m = _module()

    retry_manifest = tmp_path / "retry.jsonl"
    retry_result = tmp_path / "retry-result.json"

    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_MANIFEST_PATH",
        retry_manifest,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RESULT_PATH",
        retry_result,
    )

    events = []

    monkeypatch.setattr(
        m,
        "_verify_invocation_authority",
        lambda: events.append("verify"),
    )

    monkeypatch.setattr(
        m,
        "_execute_authorized_retry",
        lambda: events.append("execute"),
    )

    m.invoke_generation3_controlled_spread_retry_v1()

    assert events == [
        "verify",
        "execute",
    ]


def test_authority_failure_prevents_execution(monkeypatch, tmp_path):
    m = _module()

    retry_manifest = tmp_path / "retry.jsonl"
    retry_result = tmp_path / "retry-result.json"

    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_MANIFEST_PATH",
        retry_manifest,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RESULT_PATH",
        retry_result,
    )

    monkeypatch.setattr(
        m,
        "_verify_invocation_authority",
        lambda: (_ for _ in ()).throw(
            ValueError("authority rejected")
        ),
    )

    monkeypatch.setattr(
        m,
        "_execute_authorized_retry",
        lambda: pytest.fail(
            "execution must not be reached"
        ),
    )

    with pytest.raises(
        ValueError,
        match="authority rejected",
    ):
        m.invoke_generation3_controlled_spread_retry_v1()


def test_execution_delegates_to_frozen_m156_entrypoint(monkeypatch):
    m = _module()

    events = []

    monkeypatch.setattr(
        m,
        "execute_generation3_spread_acquisition_controlled_retry_v1",
        lambda: events.append("m156"),
    )

    m._execute_authorized_retry()

    assert events == ["m156"]
