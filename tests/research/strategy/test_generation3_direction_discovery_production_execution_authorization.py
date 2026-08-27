from __future__ import annotations
import hashlib, json
from pathlib import Path

ARTIFACT = Path("docs/strategy-research/generation-3/108-generation-3-direction-discovery-production-execution-authorization.json")
RESULT = Path("results/strategy_research/generation_3/direction_discovery_result.json")
def _load(): return json.loads(ARTIFACT.read_text())
def _sha(path): return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()
def _identity(d):
    m=dict(d); m.pop("production_execution_authorization_identity")
    return "sha256:"+hashlib.sha256(json.dumps(m,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def test_authority_identity_lineage_and_all_inputs() -> None:
    d=_load(); assert d["production_execution_authorization_identity"] == _identity(d)
    assert d["source_m107_identity"] == "sha256:32ac6923099814a31c149b5794fe8cdcaaec20d28c1e4397c90f3109f51e9695"
    assert len(d["production_input_bindings"]) == 22
    for binding in d["production_input_bindings"]: assert _sha(binding["path"]) == binding["sha256"]

def test_one_shot_scope_and_preexecution_blindness() -> None:
    d=_load(); assert d["runtime_invocation_authorized"] is True
    assert d["authorization_cardinality"] == "EXACTLY_ONE_PRODUCTION_INVOCATION"
    assert d["canonical_result_destination"] == str(RESULT)
    assert d["fail_if_destination_exists"] is True
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["production_forward_returns_materialized"] is False
    assert not RESULT.exists()
    assert d["terminal_disposition"] == "DIRECTION_DISCOVERY_PRODUCTION_EXECUTION_AUTHORIZED_ONE_SHOT_NOT_YET_INVOKED"
