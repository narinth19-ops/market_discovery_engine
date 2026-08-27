from __future__ import annotations
import hashlib, json
from pathlib import Path

ARTIFACT=Path("docs/strategy-research/generation-3/144-generation-3-production-runtime-ingress-input-identity-freeze.json")
RESULT=Path("results/strategy_research/generation_3/historical_evaluation_result.json")
M139=Path("docs/strategy-research/generation-3/139-generation-3-fresh-historical-runtime-execution-authorization.json")
def _load(path=ARTIFACT): return json.loads(path.read_text())
def _sha(path): return "sha256:"+hashlib.sha256(Path(path).read_bytes()).hexdigest()
def _identity(d):
    m=dict(d);m.pop("production_runtime_ingress_input_identity_freeze_identity")
    return "sha256:"+hashlib.sha256(json.dumps(m,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def test_identity_lineage_and_exact_code_bytes() -> None:
    d=_load(); assert d["production_runtime_ingress_input_identity_freeze_identity"]==_identity(d)
    assert d["source_m142_identity"]=="sha256:8bbc7cc200e09a9b0937f40ecf9a1f268947e4ce06923e8582e8f4495d5d435c"
    assert d["source_m143_commit"]=="e1881631cbe392aabfbf46a061bce236b8204e62"
    assert d["source_m143_identity"]=="sha256:044bff2904fb10329e61a5c40da2ed92064578da870895aa67a18b4b941ba721"
    for path, identity in d["implementation_identities"].items(): assert _sha(path)==identity

def test_exact_family_and_semantics() -> None:
    d=_load(); assert d["hypothesis_ids"]==["G3_DESIGN_02_V1","G3_DESIGN_04_V1","G3_DESIGN_07_V1","G3_DESIGN_08_V1","G3_DESIGN_10_V1"]
    assert d["direction"]=="SHORT" and d["direction_value"]==-1
    assert d["execution_semantics"]=={"entry":"EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN","atr":"CONDITION_BAR_ATR14","take_profit_atr14_multiple":1.25,"stop_loss_atr14_multiple":0.9,"same_bar":"EXCLUDE_EXPLICITLY","timeout_bars":10,"sizing":"0.001"}

def test_all_physical_inputs_are_directly_byte_bound() -> None:
    d=_load(); assert len(d["observation_partitions"])==11; assert len(d["raw_bar_partitions"])==11
    for binding in d["observation_partitions"]+d["raw_bar_partitions"]: assert _sha(binding["path"])==binding["sha256"]
    assert d["raw_2026_representation"]=="CONSOLIDATED_DAT_ASCII_XAUUSD_M1_2026_CSV_ONLY"
    assert d["monthly_2026_files_authorized"] is False

def test_structural_preflight_and_cost_mapping_are_frozen() -> None:
    d=_load(); p=d["raw_bar_structural_preflight"]
    assert all(p.values())
    assert d["cost_scenarios"]=={"S00_EXPLICIT_ZERO":[0.0,0.0,0.0,0.0],"S01_SPREAD":[0.00025,0.0,0.0,0.0],"S02_COMMISSION":[0.0,0.00025,0.0,0.0],"S03_SLIPPAGE":[0.0,0.0,0.00025,0.0],"S04_FINANCING":[0.0,0.0,0.0,0.00025],"S05_JOINT":[0.00025,0.00025,0.00025,0.00025]}

def test_ready_but_not_authorized_or_invoked() -> None:
    d=_load(); m139=_load(M139)
    assert d["production_runtime_ingress_ready"] is True
    assert d["runtime_invocation_authorized"] is False
    assert d["historical_result_materialization_authorized"] is False
    assert d["actual_runtime_invocation_performed"] is False
    assert d["m139_authorization_consumed"] is False
    assert m139["actual_runtime_invocation_performed"] is False
    assert d["stale_m76_m77_m78_reusable"] is False
    assert not RESULT.exists()
    assert d["terminal_disposition"]=="GENERATION3_PRODUCTION_RUNTIME_INGRESS_AND_INPUT_IDENTITIES_FROZEN_FRESH_EXECUTION_AUTHORITY_REQUIRED"
