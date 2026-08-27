from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "120-generation-3-execution-authority-acquisition-readjudication.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M119 = (
    "sha256:"
    "b0286341be605c4fcb26912d22e15b51b474b1b034c0c640415552e027e31ea5"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop(
        "execution_authority_acquisition_readjudication_identity"
    )

    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_lineage() -> None:
    d = _load()

    assert (
        d["execution_authority_acquisition_readjudication_identity"]
        == _identity(d)
    )
    assert d["source_m119_identity"] == M119


def test_direction_qualified_family_is_immutable() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5
    assert d["direction_mutation_authorized"] is False
    assert d["unresolved_hypothesis_rescue_authorized"] is False


def test_entry_timestamp_requires_new_scientific_authority() -> None:
    d = _load()

    assert d["entry_timestamp_status"] == "UNRESOLVED"
    assert d["entry_timestamp_selected_value"] is None
    assert d["entry_timestamp_unique_native_rule_available"] is False

    assert d["entry_timestamp_authority_required"] == (
        "GENERATION3_EX_ANTE_ENTRY_TIMESTAMP_POLICY"
    )


def test_entry_price_is_dependent_not_independent_choice() -> None:
    d = _load()

    assert d["entry_price_status"] == "DEPENDENT_UNRESOLVED"
    assert d["entry_price_selected_value"] is None

    assert d["entry_price_resolution_rule"] == (
        "EXACT_CANONICAL_BAR_AT_FROZEN_ENTRY_TIMESTAMP"
    )

    assert d["entry_price_independent_owner_choice_required"] is False


def test_tp_and_sl_require_new_barrier_scale_authority() -> None:
    d = _load()

    assert d["take_profit_status"] == "UNRESOLVED"
    assert d["stop_loss_status"] == "UNRESOLVED"

    assert d["take_profit_selected_value"] is None
    assert d["stop_loss_selected_value"] is None

    assert d["generation3_native_barrier_scale_authority_available"] is False

    assert d["barrier_scale_authority_required"] == (
        "GENERATION3_EX_ANTE_TP_SL_SCALE_POLICY"
    )


def test_prior_native_scale_and_temporal_authorities_do_not_resolve_barriers() -> None:
    d = _load()

    assert d["m33_scope"] == "POSITION_SIZING_SCALE_ONLY"
    assert d["m34_scope"] == "TIMEOUT_TEMPORAL_HORIZON_ONLY"

    assert d["m33_authoritative_for_tp_sl"] is False
    assert d["m34_authoritative_for_entry_timestamp"] is False


def test_generation1_execution_defaults_are_not_authority() -> None:
    d = _load()

    assert d["generation1_next_bar_open_inherited"] is False
    assert d["generation1_one_atr_tp_inherited"] is False
    assert d["generation1_one_atr_sl_inherited"] is False


def test_historical_evaluation_remains_closed() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["parameter_optimization_authorized"] is False
    assert d["profitability_conditioned_selection_authorized"] is False

    assert not HISTORICAL.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_EXECUTION_AUTHORITY_ACQUISITION_REQUIRED_"
        "ENTRY_TIMESTAMP_AND_TP_SL_SCALE_UNRESOLVED_"
        "ENTRY_PRICE_DEPENDENT_HISTORICAL_EVALUATION_FAIL_CLOSED"
    )
