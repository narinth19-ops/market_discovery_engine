import hashlib
import json
from pathlib import Path


MANIFEST = Path(
    "docs/strategy-research/generation-3/"
    "147-generation-3-empirical-cost-source-manifest-authority.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result_corrective_v1.json"
)
CONCLUSION = Path(
    "results/strategy_research/generation_3/"
    "gross_property_conclusion_corrective_v1.json"
)
M146 = "sha256:52f9d25e24f62016bbdb6f5b6e079e699e0b5322ca58bf4446da33e8c0cd0d38"
RESULT_SHA = "b31f3880db7b498215880c5bc47eb68424b574ad7b1c8adfe2e88b9713cf4591"
CONCLUSION_SHA = "2659634806461583549482d323e9ada3f65eb5b10d4577dabd22084748a72459"


def _load():
    return json.loads(MANIFEST.read_text())


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_has_valid_canonical_identity() -> None:
    document = _load()
    identity = document.pop("empirical_cost_source_authority_identity")
    encoded = json.dumps(
        document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    assert identity == "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_manifest_binds_exact_economic_feasibility_contract() -> None:
    assert _load()["source_economic_feasibility_v1_contract_identity"] == M146


def test_manifest_represents_exact_components_separately() -> None:
    assert list(_load()["components"]) == [
        "spread",
        "commission",
        "slippage",
        "financing",
    ]


def test_all_missing_empirical_sources_remain_unavailable() -> None:
    components = _load()["components"]
    assert all(item["status"] == "UNAVAILABLE" for item in components.values())
    assert all(item["source_provenance"] is None for item in components.values())
    assert all(item["source_identity"] is None for item in components.values())
    assert all(item["source_sha256"] is None for item in components.values())
    assert all(item["coverage"] is None for item in components.values())


def test_spread_and_commission_are_first_acquisition_priority() -> None:
    priority = _load()["acquisition_priority"]
    assert priority["tier_1"] == ["spread", "commission"]
    assert set(priority["tier_2"]) == {"slippage", "financing"}


def test_component_authority_requirements_are_explicit() -> None:
    components = _load()["components"]
    assert components["spread"]["required_evidence"] == (
        "EMPIRICAL_BID_ASK_OR_EQUIVALENT_QUOTE_SOURCE"
    )
    assert components["commission"]["required_evidence"] == (
        "EXPLICIT_VENUE_ACCOUNT_FEE_SCHEDULE"
    )
    assert components["slippage"]["required_evidence"] == (
        "EMPIRICAL_EXECUTION_SLIPPAGE_OBSERVATIONS"
    )
    assert components["financing"]["required_evidence"] == (
        "EMPIRICAL_SWAP_ROLLOVER_SCHEDULE"
    )


def test_timezone_and_rollover_semantics_are_not_invented() -> None:
    components = _load()["components"]
    assert components["spread"]["source_timezone"] is None
    assert components["slippage"]["source_timezone"] is None
    assert components["financing"]["rollover_timezone"] is None
    assert components["financing"]["rollover_boundary"] is None
    assert components["financing"]["application_rule"] == (
        "ONLY_TRADES_CROSSING_ACTUAL_ROLLOVER_BOUNDARY"
    )


def test_stress_assumptions_and_outcomes_cannot_supply_authority() -> None:
    independence = _load()["authority_independence"]
    assert independence["break_even_expectancy_may_supply_source"] is False
    assert independence["gross_result_may_supply_cost"] is False
    assert independence["stress_0_00025_may_supply_cost"] is False
    assert independence["stress_0_001_joint_may_supply_cost"] is False
    assert independence["profitability_may_select_source"] is False


def test_manifest_does_not_authorize_or_run_economic_evaluation() -> None:
    document = _load()
    assert document["empirical_cost_values"] is None
    assert document["economic_evaluation_authorized"] is False
    assert document["economic_evaluation_performed"] is False
    assert document["final_economic_evaluator_implemented"] is False
    assert document["terminal_disposition"] == (
        "EMPIRICAL_COST_SOURCE_AUTHORITY_FROZEN_ALL_COMPONENTS_UNAVAILABLE"
    )


def test_frozen_gross_artifacts_remain_byte_identical() -> None:
    assert _sha(RESULT) == RESULT_SHA
    assert _sha(CONCLUSION) == CONCLUSION_SHA
