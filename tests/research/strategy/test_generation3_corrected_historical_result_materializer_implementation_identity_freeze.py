from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "138-generation-3-corrected-historical-result-materializer-implementation-identity-freeze.json"
)

MATERIALIZER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_result_materializer.py"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

EXPECTED_MATERIALIZER_SHA256 = (
    "cf60b42ecce767bf3c5e418d4c907cdcd7075cdc8831965e138fd5523824df01"
)

EXPECTED_M136 = (
    "sha256:81f2e2831f41482acd750e15717e5c8c"
    "44bebc37a9551667fea1479ca3e4a6f8"
)

EXPECTED_M134 = (
    "sha256:27ac249804b461707bef5040896a0d34"
    "e4aa81d2a978bfea98a2ba42d65fc007"
)

EXPECTED_M135 = (
    "sha256:0747efac0715b30f4d05c8e2d63ccd"
    "ba837c2689ae66ba0c18192bf18fe57ee1"
)

EXPECTED_M137_COMMIT = (
    "b8ecb8f352cd8c9fe9cbca81b1cda3176fd1ec5d"
)


def _load() -> dict[str, object]:
    assert ARTIFACT.exists(), f"missing required M138 artifact: {ARTIFACT}"
    return json.loads(ARTIFACT.read_text())


def _identity(document: dict[str, object]) -> str:
    material = dict(document)
    material.pop(
        "corrected_historical_result_materializer_implementation_identity_freeze_identity"
    )
    payload = json.dumps(
        material,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def test_exact_materializer_implementation_sha_is_frozen() -> None:
    d = _load()

    observed = hashlib.sha256(MATERIALIZER.read_bytes()).hexdigest()

    assert observed == EXPECTED_MATERIALIZER_SHA256
    assert (
        d["historical_result_materializer_implementation_identity"]
        == f"sha256:{EXPECTED_MATERIALIZER_SHA256}"
    )


def test_m138_identity_is_canonical() -> None:
    d = _load()

    assert (
        d[
            "corrected_historical_result_materializer_implementation_identity_freeze_identity"
        ]
        == _identity(d)
    )


def test_current_materializer_authority_lineage_is_bound() -> None:
    d = _load()

    assert d["source_m136_identity"] == EXPECTED_M136
    assert d["source_m134_identity"] == EXPECTED_M134
    assert d["source_m135_identity"] == EXPECTED_M135
    assert d["source_m137_commit"] == EXPECTED_M137_COMMIT


def test_direction_qualified_family_is_exact() -> None:
    d = _load()

    assert d["strategy_scope"] == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5


def test_execution_semantics_are_preserved() -> None:
    d = _load()

    assert (
        d["entry_timestamp_semantics"]
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
    )
    assert (
        d["entry_price_semantics"]
        == "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
    )

    assert d["take_profit_atr14_multiple"] == 1.25
    assert d["stop_loss_atr14_multiple"] == 0.90

    assert (
        d["ambiguous_same_bar_barrier_treatment"]
        == "EXCLUDE_EXPLICITLY"
    )

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert d["position_sizing_magnitude"] == "0.001"


def test_exact_six_cost_scenarios_are_preserved() -> None:
    d = _load()

    assert d["authorized_cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]


def test_result_identity_and_destination_contract_are_preserved() -> None:
    d = _load()

    assert (
        d["historical_result_destination"]
        == "results/strategy_research/generation_3/"
        "historical_evaluation_result.json"
    )

    assert (
        d["result_identity_algorithm"]
        == "SHA256_CANONICAL_JSON_SORT_KEYS_COMPACT_SEPARATORS"
    )

    assert d["result_identity_required"] is True
    assert d["result_exclusive_create_required"] is True
    assert d["result_overwrite_allowed"] is False


def test_old_runtime_and_materializer_lineage_is_non_reusable() -> None:
    d = _load()

    assert d["old_m75_materializer_contract_reusable"] is False
    assert d["old_m76_materializer_identity_freeze_reusable"] is False
    assert d["old_m77_runtime_preflight_reusable"] is False
    assert d["old_m78_execution_authorization_reusable"] is False


def test_runtime_inputs_and_scientific_parameters_are_immutable() -> None:
    d = _load()

    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_mutation_allowed"] is False
    assert d["scientific_parameter_mutation_allowed"] is False

    assert d["optimization_authorized"] is False
    assert d["parameter_search_allowed"] is False


def test_identity_freeze_does_not_authorize_execution() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_result_materialization_authorized"] is False
    assert d["one_shot_execution_authorized"] is False


def test_historical_result_remains_absent() -> None:
    _load()
    assert not RESULT.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "CORRECTED_GENERATION3_HISTORICAL_RESULT_MATERIALIZER_"
        "IMPLEMENTATION_IDENTITY_FROZEN_"
        "FRESH_RUNTIME_EXECUTION_AUTHORITY_REQUIRED"
    )
