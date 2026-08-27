import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "135-generation-3-fresh-runtime-input-and-result-destination-preflight.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict:
    return json.loads(PATH.read_text())


def _identity(document: dict) -> str:
    material = dict(document)
    material.pop(
        "fresh_runtime_input_and_result_destination_preflight_identity"
    )
    payload = json.dumps(
        material,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def test_identity_is_canonical() -> None:
    d = _load()

    assert (
        d["fresh_runtime_input_and_result_destination_preflight_identity"]
        == _identity(d)
    )


def test_current_corrected_runtime_identity_freeze_is_bound() -> None:
    d = _load()

    assert d["source_m134_identity"] == (
        "sha256:27ac249804b461707bef5040896a0d34"
        "e4aa81d2a978bfea98a2ba42d65fc007"
    )


def test_current_scientific_lineage_is_bound() -> None:
    d = _load()

    assert d["source_m117_identity"] == (
        "sha256:484496142ac0f93ef4e04956d0a814a8"
        "2bc1a1b182667040d69939d24b6a4baa"
    )

    assert d["source_m118_identity"] == (
        "sha256:323aac72cacab9c6545b93701faafcc8"
        "dabd180fc343df6bd37c43a620516dfb"
    )

    assert d["source_m121_identity"] == (
        "sha256:d79af069c2202e7e902d6716151ad44f"
        "798628b654e9268608015ee395370348"
    )

    assert d["source_m127_identity"] == (
        "sha256:89f843247c2599021c0a992ed7976f6b"
        "da634c6a965055d934950278457d5193"
    )


def test_direction_qualified_strategy_scope_is_exact() -> None:
    d = _load()

    assert d["strategy_scope"] == (
        "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    )
    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5


def test_result_destination_is_exact_and_non_overwrite() -> None:
    d = _load()

    assert d["historical_result_destination"] == (
        "results/strategy_research/generation_3/"
        "historical_evaluation_result.json"
    )
    assert d["historical_result_destination_must_be_absent"] is True
    assert d["result_identity_required"] is True
    assert d["result_overwrite_allowed"] is False


def test_direction_discovery_result_may_preexist() -> None:
    d = _load()

    assert d["direction_discovery_result_may_preexist"] is True
    assert d["direction_discovery_result_is_historical_result"] is False


def test_runtime_inputs_are_immutable() -> None:
    d = _load()

    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_mutation_allowed"] is False
    assert d["hypothesis_family_mutation_allowed"] is False
    assert d["direction_mutation_allowed"] is False


def test_corrected_execution_parameters_are_preserved() -> None:
    d = _load()

    assert d["entry_timestamp_semantics"] == (
        "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
    )
    assert d["entry_price_semantics"] == (
        "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
    )
    assert d["take_profit_atr14_multiple"] == 1.25
    assert d["stop_loss_atr14_multiple"] == 0.90
    assert d["ambiguous_same_bar_barrier_treatment"] == (
        "EXCLUDE_EXPLICITLY"
    )
    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert d["position_sizing_magnitude"] == "0.001"


def test_six_cost_scenarios_are_preserved() -> None:
    d = _load()

    assert d["authorized_cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]


def test_old_runtime_authorities_are_not_reusable() -> None:
    d = _load()

    assert d["old_m76_reusable"] is False
    assert d["old_m77_reusable"] is False
    assert d["old_m78_reusable"] is False


def test_no_parameter_search_or_optimization() -> None:
    d = _load()

    assert d["optimization_authorized"] is False
    assert d["parameter_search_authorized"] is False
    assert d["cost_scenario_selection_or_removal_authorized"] is False


def test_preflight_does_not_authorize_runtime_or_materialization() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_result_materialization_authorized"] is False
    assert d["actual_runtime_invocation_performed"] is False


def test_historical_result_remains_absent() -> None:
    assert not RESULT.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_FRESH_RUNTIME_INPUT_AND_RESULT_DESTINATION_"
        "PREFLIGHT_FROZEN_FRESH_RESULT_MATERIALIZER_AND_ONE_SHOT_"
        "EXECUTION_AUTHORITY_REQUIRED"
    )
