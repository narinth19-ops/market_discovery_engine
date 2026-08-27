from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "121-generation-3-entry-timestamp-price-authority-readjudication.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M120 = (
    "sha256:"
    "48847a272ff66f0a09be360234030ca0ed2cecd44c7f37845a0e1e1962623943"
)

M20 = Path(
    "docs/strategy-research/generation-3/"
    "20-generation-3-execution-feasibility-authority.json"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop(
        "entry_timestamp_price_authority_readjudication_identity"
    )
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def test_identity_and_lineage() -> None:
    d = _load()

    assert (
        d["entry_timestamp_price_authority_readjudication_identity"]
        == _identity(d)
    )
    assert d["source_m120_identity"] == M120
    assert d["source_m20_sha256"] == _sha(M20)


def test_m120_entry_timestamp_claim_is_readjudicated() -> None:
    d = _load()

    assert d["m120_entry_timestamp_status"] == "SUPERSEDED_BY_M121"
    assert d["entry_timestamp_status"] == "RESOLVED"

    assert d["entry_timestamp_authority_class"] == (
        "EXECUTION_FEASIBILITY_CONSTRAINT"
    )
    assert d["entry_timestamp_resolution_status"] == (
        "RESOLVED_BY_FEASIBILITY_AUTHORITY"
    )


def test_entry_timestamp_rule_is_exact_t_plus_one() -> None:
    d = _load()

    assert d["entry_timestamp_rule"] == (
        "IMMEDIATE_NEXT_CANONICAL_SOURCE_INTERVAL_ONLY"
    )
    assert d["entry_timestamp_offset_minutes"] == 1
    assert d["entry_timestamp_source"] == (
        "FROZEN_GENERATION3_DECISION_TIMESTAMP"
    )

    assert d["later_available_bar_substitution_allowed"] is False
    assert d["synthetic_timestamp_substitution_allowed"] is False

    assert d["missing_immediate_next_interval_behavior"] == (
        "EXCLUDE_EVENT_WITH_EXPLICIT_REASON"
    )


def test_entry_price_is_deterministically_resolved() -> None:
    d = _load()

    assert d["entry_price_status"] == "RESOLVED"
    assert d["entry_price_field"] == "open"

    assert d["entry_price_source"] == (
        "EXACT_CANONICAL_BAR_AT_FROZEN_ENTRY_TIMESTAMP"
    )

    assert d["entry_price_independent_owner_choice_required"] is False
    assert d["condition_bar_close_allowed"] is False
    assert d["later_bar_open_substitution_allowed"] is False
    assert d["synthetic_price_substitution_allowed"] is False


def test_resolution_does_not_inherit_generation1() -> None:
    d = _load()

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["implementation_default_used_as_authority"] is False
    assert d["prior_generation_execution_inheritance"] == "PROHIBITED"


def test_no_outcome_based_resolution_was_used() -> None:
    d = _load()

    assert d["historical_outcomes_used"] is False
    assert d["parameter_search_used"] is False
    assert d["profitability_comparison_used"] is False


def test_tp_sl_remain_unresolved() -> None:
    d = _load()

    assert d["take_profit_status"] == "UNRESOLVED"
    assert d["stop_loss_status"] == "UNRESOLVED"
    assert d["tp_sl_authority_resolved_by_m121"] is False


def test_direction_family_is_unchanged() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5
    assert d["direction_mutation_authorized"] is False


def test_historical_evaluation_remains_closed() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["runtime_invocation_authorized"] is False
    assert not HISTORICAL.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_ENTRY_TIMESTAMP_AND_PRICE_AUTHORITIES_RESOLVED_"
        "BY_M20_FEASIBILITY_AUTHORITY_TP_SL_SCALE_AUTHORITY_REQUIRED_"
        "HISTORICAL_EVALUATION_FAIL_CLOSED"
    )
