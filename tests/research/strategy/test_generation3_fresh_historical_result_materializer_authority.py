from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path("docs/strategy-research/generation-3")
PATH = ROOT / (
    "136-generation-3-fresh-historical-result-materializer-authority.json"
)

M134 = ROOT / (
    "134-generation-3-corrected-runtime-implementation-identity-freeze.json"
)
M135 = ROOT / (
    "135-generation-3-fresh-runtime-input-and-result-destination-preflight.json"
)
M132 = ROOT / (
    "132-generation-3-corrected-historical-runtime-adapter-contract.json"
)
M129 = ROOT / (
    "129-generation-3-corrected-execution-contract-boundary.json"
)
M127 = ROOT / (
    "127-generation-3-owner-tp-sl-barrier-policy-authority-freeze.json"
)
M121 = ROOT / (
    "121-generation-3-entry-timestamp-price-authority-readjudication.json"
)
M118 = ROOT / (
    "118-generation-3-direction-qualified-strategy-family-boundary.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load(path: Path) -> dict:
    return json.loads(path.read_text())


def _identity(document: dict) -> str:
    material = dict(document)
    material.pop(
        "fresh_historical_result_materializer_authority_identity"
    )
    encoded = json.dumps(
        material,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_authority_artifact_exists() -> None:
    assert PATH.exists()


def test_authority_identity_is_canonical() -> None:
    d = _load(PATH)
    assert (
        d["fresh_historical_result_materializer_authority_identity"]
        == _identity(d)
    )


def test_current_corrected_runtime_lineage_is_bound() -> None:
    d = _load(PATH)

    assert d["source_m134_identity"] == _load(M134)[
        "corrected_runtime_implementation_identity_freeze_identity"
    ]
    assert d["source_m135_identity"] == _load(M135)[
        "fresh_runtime_input_and_result_destination_preflight_identity"
    ]
    assert d["source_m132_identity"] == _load(M132)[
        "corrected_historical_runtime_adapter_contract_identity"
    ]
    assert d["source_m129_identity"] == _load(M129)[
        "corrected_generation3_execution_contract_boundary_identity"
    ]
    assert d["source_m127_identity"] == _load(M127)[
        "owner_tp_sl_barrier_policy_authority_freeze_identity"
    ]
    assert d["source_m121_identity"] == _load(M121)[
        "entry_timestamp_price_authority_readjudication_identity"
    ]
    assert d["source_m118_identity"] == _load(M118)[
        "direction_qualified_strategy_family_boundary_identity"
    ]


def test_materializer_scope_is_exact_direction_qualified_family() -> None:
    d = _load(PATH)

    assert d["strategy_scope"] == (
        "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    )
    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5
    assert d["hypothesis_family_mutation_allowed"] is False
    assert d["direction_mutation_allowed"] is False


def test_exact_execution_semantics_are_preserved() -> None:
    d = _load(PATH)

    assert d["entry_timestamp_semantics"] == (
        "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
    )
    assert d["entry_price_semantics"] == (
        "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
    )

    assert d["barrier_scale_unit"] == (
        "CONDITION_BAR_ATR14_MULTIPLE"
    )
    assert d["take_profit_atr14_multiple"] == 1.25
    assert d["stop_loss_atr14_multiple"] == 0.90

    assert d["ambiguous_same_bar_barrier_treatment"] == (
        "EXCLUDE_EXPLICITLY"
    )
    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert d["position_sizing_magnitude"] == "0.001"


def test_all_six_cost_scenarios_are_required() -> None:
    d = _load(PATH)

    assert d["authorized_cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]
    assert d["cost_scenario_removal_allowed"] is False


def test_result_schema_and_identity_contract_are_frozen() -> None:
    d = _load(PATH)

    assert d["historical_result_destination"] == (
        "results/strategy_research/generation_3/"
        "historical_evaluation_result.json"
    )

    assert d["historical_result_schema_version"] == 1

    assert d["historical_result_required_top_level_fields"] == [
        "schema_version",
        "strategy_scope",
        "qualified_direction",
        "qualified_hypothesis_count",
        "execution_contract_identity",
        "runtime_implementation_identity",
        "runtime_input_preflight_identity",
        "cost_scenarios",
        "hypothesis_results",
        "historical_evaluation_result_identity",
    ]

    assert d["result_identity_algorithm"] == (
        "SHA256_CANONICAL_JSON_SORT_KEYS_COMPACT_SEPARATORS"
    )
    assert d["result_identity_field"] == (
        "historical_evaluation_result_identity"
    )
    assert d["result_identity_required"] is True
    assert d["deterministic_result_schema_required"] is True


def test_materializer_is_exclusive_create_and_fail_closed() -> None:
    d = _load(PATH)

    assert d["result_creation_semantics"] == "EXCLUSIVE_CREATE"
    assert d["result_overwrite_allowed"] is False
    assert d["existing_destination_behavior"] == (
        "FAIL_CLOSED_NO_OVERWRITE"
    )
    assert d["partial_result_publication_allowed"] is False
    assert d["atomic_final_publication_required"] is True


def test_runner_output_is_required_and_not_mutated() -> None:
    d = _load(PATH)

    assert d["runner_output_required"] is True
    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_mutation_allowed"] is False
    assert d["scientific_parameter_mutation_allowed"] is False
    assert d["optimization_authorized"] is False
    assert d["parameter_search_allowed"] is False


def test_same_bar_exclusions_cannot_become_synthetic_trades() -> None:
    d = _load(PATH)

    assert d["same_bar_ambiguous_events_are_exclusions"] is True
    assert d["same_bar_synthetic_trade_materialization_allowed"] is False
    assert d["excluded_event_reclassification_allowed"] is False


def test_old_materializer_lineage_is_non_reusable() -> None:
    d = _load(PATH)

    assert d["old_m73_materializer_binding_reusable"] is False
    assert d["old_m76_materializer_identity_freeze_reusable"] is False
    assert d["old_m77_result_preflight_reusable"] is False
    assert d["old_m78_execution_authorization_reusable"] is False

    assert d["stale_runtime_adapter_identity"] == (
        "sha256:28760f19ed28adbb5c05f6fd10ac51e6"
        "bbe30e560e564457debfc99fa76a634e"
    )


def test_m136_does_not_authorize_execution_or_materialization() -> None:
    d = _load(PATH)

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_result_materialization_authorized"] is False
    assert d["one_shot_execution_authorized"] is False
    assert d["historical_strategy_pnl_inspected"] is False
    assert d["historical_evaluation_performed"] is False


def test_historical_result_remains_absent() -> None:
    assert not RESULT.exists()


def test_terminal_disposition() -> None:
    d = _load(PATH)

    assert d["terminal_disposition"] == (
        "FRESH_GENERATION3_HISTORICAL_RESULT_MATERIALIZER_AUTHORITY_"
        "FROZEN_IMPLEMENTATION_UPDATE_AND_FRESH_EXECUTION_AUTHORITY_REQUIRED"
    )
