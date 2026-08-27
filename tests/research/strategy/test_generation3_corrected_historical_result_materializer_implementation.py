from __future__ import annotations

import hashlib
import importlib
import json
from pathlib import Path

import pytest


M136 = Path(
    "docs/strategy-research/generation-3/"
    "136-generation-3-fresh-historical-result-materializer-authority.json"
)

MATERIALIZER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_result_materializer.py"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

CURRENT_M136_IDENTITY = (
    "sha256:81f2e2831f41482acd750e15717e5c8c"
    "44bebc37a9551667fea1479ca3e4a6f8"
)

STALE_M73_IDENTITY = (
    "sha256:28760f19ed28adbb5c05f6fd10ac51e6"
    "bbe30e560e564457debfc99fa76a634e"
)


def _module():
    return importlib.import_module(
        "src.research.strategy."
        "generation3_historical_evaluation_result_materializer"
    )


def _load_m136() -> dict:
    return json.loads(M136.read_text())


def _canonical_identity(document: dict) -> str:
    encoded = json.dumps(
        document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_m136_identity_is_exact() -> None:
    d = _load_m136()

    material = dict(d)
    observed = material.pop(
        "fresh_historical_result_materializer_authority_identity"
    )

    assert observed == _canonical_identity(material)
    assert observed == CURRENT_M136_IDENTITY


def test_materializer_binds_current_m136_authority() -> None:
    m = _module()

    assert (
        m.GENERATION3_FRESH_HISTORICAL_RESULT_MATERIALIZER_AUTHORITY_IDENTITY
        == CURRENT_M136_IDENTITY
    )


def test_materializer_does_not_bind_stale_m73_authority() -> None:
    m = _module()

    assert not hasattr(
        m,
        "GENERATION3_HISTORICAL_EVALUATION_RUNTIME_ADAPTER_CONTRACT_IDENTITY",
    )

    assert not hasattr(
        m,
        "GENERATION3_RUNTIME_ADAPTER_CONTRACT_IDENTITY",
    )

    assert STALE_M73_IDENTITY not in MATERIALIZER.read_text()


def test_materializer_binds_exact_current_family() -> None:
    m = _module()

    assert (
        m.GENERATION3_AUTHORIZED_STRATEGY_SCOPE
        == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    )
    assert m.GENERATION3_QUALIFIED_DIRECTION == "SHORT"
    assert m.GENERATION3_QUALIFIED_HYPOTHESIS_COUNT == 5


def test_materializer_binds_exact_execution_semantics() -> None:
    m = _module()

    assert (
        m.GENERATION3_ENTRY_TIMESTAMP_SEMANTICS
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
    )
    assert (
        m.GENERATION3_ENTRY_PRICE_SEMANTICS
        == "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
    )

    assert m.GENERATION3_TAKE_PROFIT_ATR14_MULTIPLE == 1.25
    assert m.GENERATION3_STOP_LOSS_ATR14_MULTIPLE == 0.90

    assert (
        m.GENERATION3_AMBIGUOUS_SAME_BAR_BARRIER_TREATMENT
        == "EXCLUDE_EXPLICITLY"
    )

    assert m.GENERATION3_TIMEOUT_MAXIMUM_HOLDING_HORIZON == 10
    assert m.GENERATION3_TIMEOUT_UNIT == "bars"
    assert m.GENERATION3_POSITION_SIZING_MAGNITUDE == "0.001"


def test_materializer_binds_exact_six_cost_scenarios() -> None:
    m = _module()

    assert m.GENERATION3_AUTHORIZED_COST_SCENARIOS == (
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    )


def test_materializer_binds_canonical_result_destination() -> None:
    m = _module()

    assert (
        m.GENERATION3_HISTORICAL_RESULT_DESTINATION
        == RESULT
    )
    assert m.GENERATION3_RESULT_OVERWRITE_ALLOWED is False
    assert m.GENERATION3_RESULT_EXCLUSIVE_CREATE_REQUIRED is True


def test_materializer_exposes_result_identity_function() -> None:
    m = _module()

    assert hasattr(
        m,
        "compute_generation3_historical_evaluation_result_identity",
    )


def test_result_identity_is_deterministic_and_excludes_identity_field() -> None:
    m = _module()

    payload_a = {
        "schema_version": 1,
        "strategy_scope": "DIRECTION_QUALIFIED_GENERATION3_FAMILY",
        "qualified_direction": "SHORT",
        "qualified_hypothesis_count": 5,
        "execution_contract_identity": "sha256:" + "1" * 64,
        "runtime_implementation_identity": "sha256:" + "2" * 64,
        "runtime_input_preflight_identity": "sha256:" + "3" * 64,
        "cost_scenarios": ["S00_EXPLICIT_ZERO"],
        "hypothesis_results": [],
    }

    payload_b = {
        "hypothesis_results": [],
        "cost_scenarios": ["S00_EXPLICIT_ZERO"],
        "runtime_input_preflight_identity": "sha256:" + "3" * 64,
        "runtime_implementation_identity": "sha256:" + "2" * 64,
        "execution_contract_identity": "sha256:" + "1" * 64,
        "qualified_hypothesis_count": 5,
        "qualified_direction": "SHORT",
        "strategy_scope": "DIRECTION_QUALIFIED_GENERATION3_FAMILY",
        "schema_version": 1,
    }

    first = (
        m.compute_generation3_historical_evaluation_result_identity(
            payload_a
        )
    )
    second = (
        m.compute_generation3_historical_evaluation_result_identity(
            payload_b
        )
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == 71

    payload_with_identity = dict(payload_a)
    payload_with_identity[
        "historical_evaluation_result_identity"
    ] = first

    assert (
        m.compute_generation3_historical_evaluation_result_identity(
            payload_with_identity
        )
        == first
    )


def test_materializer_validates_exact_required_result_schema() -> None:
    m = _module()

    assert hasattr(
        m,
        "validate_generation3_historical_evaluation_result",
    )

    payload = {
        "schema_version": 1,
        "strategy_scope": "DIRECTION_QUALIFIED_GENERATION3_FAMILY",
        "qualified_direction": "SHORT",
        "qualified_hypothesis_count": 5,
        "execution_contract_identity": "sha256:" + "1" * 64,
        "runtime_implementation_identity": "sha256:" + "2" * 64,
        "runtime_input_preflight_identity": "sha256:" + "3" * 64,
        "cost_scenarios": [
            "S00_EXPLICIT_ZERO",
            "S01_SPREAD",
            "S02_COMMISSION",
            "S03_SLIPPAGE",
            "S04_FINANCING",
            "S05_JOINT",
        ],
        "hypothesis_results": [],
    }

    payload[
        "historical_evaluation_result_identity"
    ] = m.compute_generation3_historical_evaluation_result_identity(
        payload
    )

    m.validate_generation3_historical_evaluation_result(payload)


def test_materializer_rejects_family_mutation() -> None:
    m = _module()

    payload = {
        "schema_version": 1,
        "strategy_scope": "COMPLETE_FROZEN_GENERATION3_FAMILY",
        "qualified_direction": "SHORT",
        "qualified_hypothesis_count": 5,
        "execution_contract_identity": "sha256:" + "1" * 64,
        "runtime_implementation_identity": "sha256:" + "2" * 64,
        "runtime_input_preflight_identity": "sha256:" + "3" * 64,
        "cost_scenarios": [
            "S00_EXPLICIT_ZERO",
            "S01_SPREAD",
            "S02_COMMISSION",
            "S03_SLIPPAGE",
            "S04_FINANCING",
            "S05_JOINT",
        ],
        "hypothesis_results": [],
    }

    payload[
        "historical_evaluation_result_identity"
    ] = m.compute_generation3_historical_evaluation_result_identity(
        payload
    )

    with pytest.raises(ValueError):
        m.validate_generation3_historical_evaluation_result(payload)


def test_materializer_rejects_cost_scenario_mutation() -> None:
    m = _module()

    payload = {
        "schema_version": 1,
        "strategy_scope": "DIRECTION_QUALIFIED_GENERATION3_FAMILY",
        "qualified_direction": "SHORT",
        "qualified_hypothesis_count": 5,
        "execution_contract_identity": "sha256:" + "1" * 64,
        "runtime_implementation_identity": "sha256:" + "2" * 64,
        "runtime_input_preflight_identity": "sha256:" + "3" * 64,
        "cost_scenarios": [
            "S00_EXPLICIT_ZERO",
        ],
        "hypothesis_results": [],
    }

    payload[
        "historical_evaluation_result_identity"
    ] = m.compute_generation3_historical_evaluation_result_identity(
        payload
    )

    with pytest.raises(ValueError):
        m.validate_generation3_historical_evaluation_result(payload)


def test_materializer_entry_point_remains_fail_closed_without_authority(
    tmp_path: Path,
) -> None:
    m = _module()

    destination = tmp_path / "historical_evaluation_result.json"

    with pytest.raises(RuntimeError):
        m.materialize_generation3_historical_evaluation_result(
            {},
            destination=destination,
        )

    assert not destination.exists()


def test_materializer_import_does_not_create_historical_result() -> None:
    _module()
    assert not RESULT.exists()


def test_materializer_does_not_authorize_runtime_execution() -> None:
    m = _module()

    assert m.GENERATION3_RUNTIME_INVOCATION_AUTHORIZED is False
    assert m.GENERATION3_RESULT_MATERIALIZATION_AUTHORIZED is False
    assert m.GENERATION3_ONE_SHOT_EXECUTION_AUTHORIZED is False


def test_materializer_cannot_optimize_or_mutate_parameters() -> None:
    m = _module()

    assert m.GENERATION3_OPTIMIZATION_AUTHORIZED is False
    assert m.GENERATION3_PARAMETER_SEARCH_ALLOWED is False
    assert m.GENERATION3_RUNTIME_INPUT_MUTATION_ALLOWED is False
    assert m.GENERATION3_SCIENTIFIC_PARAMETER_MUTATION_ALLOWED is False
