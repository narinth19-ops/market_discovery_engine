from __future__ import annotations
import hashlib, json
from pathlib import Path

ARTIFACT=Path("docs/strategy-research/generation-3/145-generation-3-post-m144-fresh-historical-runtime-execution-authorization.json")
RESULT=Path("results/strategy_research/generation_3/historical_evaluation_result.json")
M139=Path("docs/strategy-research/generation-3/139-generation-3-fresh-historical-runtime-execution-authorization.json")
def _load(path=ARTIFACT): return json.loads(path.read_text())
def _identity(d):
    m=dict(d);m.pop("post_m144_fresh_historical_runtime_execution_authorization_identity")
    return "sha256:"+hashlib.sha256(json.dumps(m,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def test_m145_identity_and_complete_authority_chain() -> None:
    d=_load(); assert d["post_m144_fresh_historical_runtime_execution_authorization_identity"]==_identity(d)
    assert d["authority_chain"]=={
        "m118":"sha256:323aac72cacab9c6545b93701faafcc8dabd180fc343df6bd37c43a620516dfb",
        "m121":"sha256:d79af069c2202e7e902d6716151ad44f798628b654e9268608015ee395370348",
        "m127":"sha256:89f843247c2599021c0a992ed7976f6bda634c6a965055d934950278457d5193",
        "m129":"sha256:3aae3e5680d2beac2f378188cb49fa8bdd667cc570cdfb52e23db3c9a0bcc011",
        "m134":"sha256:27ac249804b461707bef5040896a0d34e4aa81d2a978bfea98a2ba42d65fc007",
        "m136":"sha256:81f2e2831f41482acd750e15717e5c8c44bebc37a9551667fea1479ca3e4a6f8",
        "m138":"sha256:b9319cb9787416ef6d588ce37a1282d9bbfbc1d04cc8e14b98004c8045f2d078",
        "m142":"sha256:8bbc7cc200e09a9b0937f40ecf9a1f268947e4ce06923e8582e8f4495d5d435c",
        "m143":"sha256:044bff2904fb10329e61a5c40da2ed92064578da870895aa67a18b4b941ba721",
        "m144":"sha256:fb4228fc019bdd93595ac397803028fa4d453db1736c94cad541610348cd0ba0",
    }

def test_exact_scientific_contract_is_immutable() -> None:
    d=_load(); assert d["strategy_scope"]=="DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    assert d["qualified_direction"]=="SHORT" and d["execution_direction"]==-1
    assert d["qualified_hypothesis_ids"]==["G3_DESIGN_02_V1","G3_DESIGN_04_V1","G3_DESIGN_07_V1","G3_DESIGN_08_V1","G3_DESIGN_10_V1"]
    assert d["execution_semantics"]=={"entry":"EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN","atr":"CONDITION_BAR_ATR14","take_profit_atr14_multiple":1.25,"stop_loss_atr14_multiple":0.9,"same_bar":"EXCLUDE_EXPLICITLY","timeout_bars":10,"position_sizing":"0.001"}
    assert d["cost_scenarios"]==["S00_EXPLICIT_ZERO","S01_SPREAD","S02_COMMISSION","S03_SLIPPAGE","S04_FINANCING","S05_JOINT"]
    assert d["individual_stressed_component"]==0.00025 and d["joint_stressed_total"]==0.001

def test_inputs_and_result_contract_are_exact() -> None:
    d=_load(); assert d["production_input_authority"]=="M144_EXACT_PHYSICAL_INPUT_BINDINGS"
    assert d["raw_2026_representation"]=="CONSOLIDATED_YEARLY_CSV_ONLY"
    assert d["monthly_2026_files_authorized"] is False
    assert d["result_destination"]==str(RESULT)
    assert d["destination_must_be_absent"] is True
    assert d["result_exclusive_create"] is True and d["result_overwrite_allowed"] is False
    assert d["result_identity_algorithm"]=="SHA256_CANONICAL_JSON_SORT_KEYS_COMPACT_SEPARATORS"
    assert not RESULT.exists()

def test_m139_is_unconsumed_historical_record_and_nonreusable() -> None:
    d=_load(); m139=_load(M139)
    assert d["m139_historically_valid_record"] is True
    assert d["m139_actual_runtime_invocation_performed"] is False
    assert d["m139_reusable_for_post_m144_invocation"] is False
    assert d["m139_mutation_or_retroactive_consumption_allowed"] is False
    assert m139["actual_runtime_invocation_performed"] is False

def test_one_shot_authorized_but_unconsumed() -> None:
    d=_load(); assert d["runtime_invocation_authorized"] is True
    assert d["historical_result_materialization_authorized"] is True
    assert d["actual_runtime_invocation_performed"] is False
    assert d["authorization_one_shot"] is True
    assert d["authorization_reusable_after_invocation"] is False
    for field in ("optimization_authorized","parameter_search_allowed","runtime_input_mutation_allowed","scientific_parameter_mutation_allowed","direction_mutation_allowed","hypothesis_family_mutation_allowed","cost_scenario_mutation_allowed","broker_specific_execution_authorized","live_execution_authorized"):
        assert d[field] is False
    assert d["terminal_disposition"]=="GENERATION3_POST_M144_ONE_SHOT_HISTORICAL_EXECUTION_AUTHORIZED_ACTUAL_INVOCATION_REQUIRED"
