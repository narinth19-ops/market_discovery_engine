import hashlib
import json
from pathlib import Path


CONTRACT = Path(
    "docs/strategy-research/generation-3/"
    "146-generation-3-economic-feasibility-v1-contract.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result_corrective_v1.json"
)
CONCLUSION = Path(
    "results/strategy_research/generation_3/"
    "gross_property_conclusion_corrective_v1.json"
)
RESULT_SHA = "b31f3880db7b498215880c5bc47eb68424b574ad7b1c8adfe2e88b9713cf4591"
CONCLUSION_SHA = "2659634806461583549482d323e9ada3f65eb5b10d4577dabd22084748a72459"


def _load():
    return json.loads(CONTRACT.read_text())


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_contract_exists_and_has_valid_canonical_identity() -> None:
    document = _load()
    identity = document.pop("economic_feasibility_v1_contract_identity")
    encoded = json.dumps(
        document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    assert identity == "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_contract_binds_frozen_gross_evidence_without_mutation() -> None:
    document = _load()
    assert document["source_corrective_result_sha256"] == RESULT_SHA
    assert document["source_gross_conclusion_sha256"] == CONCLUSION_SHA
    assert _sha(RESULT) == RESULT_SHA
    assert _sha(CONCLUSION) == CONCLUSION_SHA
    assert document["gross_hypothesis_mutation_allowed"] is False
    assert document["historical_evaluation_rerun_authorized"] is False
    assert document["frozen_hypothesis_ids"] == [
        "G3_DESIGN_02_V1",
        "G3_DESIGN_04_V1",
        "G3_DESIGN_07_V1",
        "G3_DESIGN_08_V1",
        "G3_DESIGN_10_V1",
    ]
    assert document["source_gross_family_disposition"] == (
        "5_OF_5_RETAINED_GROSS_PROPERTY"
    )


def test_empirical_components_have_exact_source_requirements() -> None:
    rules = _load()["empirical_component_rules"]
    assert rules["spread"]["required_source"] == (
        "EMPIRICAL_BID_ASK_OR_EQUIVALENT_QUOTE_SOURCE"
    )
    assert rules["commission"]["required_source"] == (
        "EXPLICIT_VENUE_ACCOUNT_FEE_SCHEDULE"
    )
    assert rules["slippage"]["required_source"] == (
        "EMPIRICAL_EXECUTION_SLIPPAGE_OBSERVATIONS"
    )
    assert rules["slippage"]["missing_status"] == "UNAVAILABLE"
    assert rules["financing"]["required_source"] == (
        "EMPIRICAL_SWAP_ROLLOVER_SCHEDULE"
    )
    assert rules["financing"]["application"] == (
        "ONLY_TRADES_CROSSING_ACTUAL_ROLLOVER_BOUNDARY"
    )


def test_calendar_exposure_distinctions_and_bar_count_are_frozen() -> None:
    calendar = _load()["calendar_exposure"]
    assert calendar["required_categories"] == [
        "CONTIGUOUS",
        "INTRADAY_OR_WEEKDAY_GAP",
        "WEEKEND_GAP",
    ]
    assert calendar["categories_may_be_collapsed"] is False
    assert calendar["holding_bars_semantics"] == "CANONICAL_BAR_COUNT"
    assert calendar["holding_bars_is_elapsed_clock_time"] is False
    assert calendar["holding_bars_may_proxy_rollover_crossing"] is False


def test_costs_cannot_be_inferred_or_sources_selected_from_results() -> None:
    independence = _load()["result_independence"]
    assert independence["gross_expectancy_may_infer_cost"] is False
    assert independence["break_even_threshold_may_infer_cost"] is False
    assert independence["profitability_may_select_broker_or_source"] is False
    assert independence["hypothesis_pass_status_may_select_source"] is False


def test_missing_evidence_fails_closed_without_arbitrary_constants() -> None:
    document = _load()
    assert document["missing_empirical_component_behavior"] in {
        "FAIL_CLOSED",
        "UNAVAILABLE",
    }
    assert document["arbitrary_constant_substitution_allowed"] is False
    assert document["implicit_zero_cost_allowed"] is False
    assert document["economic_claim_when_any_component_unavailable"] == (
        "PROHIBITED_FAIL_CLOSED"
    )


def test_old_cost_values_are_stress_assumptions_only() -> None:
    stress = _load()["historical_stress_assumptions"]
    assert stress["per_component_return_fraction"] == "0.00025"
    assert stress["joint_return_fraction"] == "0.001"
    assert stress["empirical_cost_authority"] is False
    assert stress["economic_feasibility_claim_allowed"] is False
    assert stress["role"] == "HISTORICAL_STRESS_ASSUMPTIONS_ONLY"


def test_contract_freezes_claim_boundary_without_evaluation() -> None:
    document = _load()
    assert document["gross_claim_boundary"] == (
        "HISTORICAL_GROSS_MATHEMATICAL_PROPERTY_ONLY"
    )
    assert document["economic_feasibility_claim_separate"] is True
    assert document["empirical_cost_result"] == "NOT_YET_AVAILABLE"
    assert document["economic_evaluation_performed"] is False
    assert document["economic_evaluation_authorized"] is False
    assert document["empirical_cost_values"] is None


def test_frozen_family_and_execution_semantics_remain_immutable() -> None:
    immutable = _load()["immutable_scientific_state"]
    assert immutable == {
        "direction_mutation_allowed": False,
        "gross_hypothesis_mutation_allowed": False,
        "timeout_mutation_allowed": False,
        "tp_sl_mutation_allowed": False,
    }
