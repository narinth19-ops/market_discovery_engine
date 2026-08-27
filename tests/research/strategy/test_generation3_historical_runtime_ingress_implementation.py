from __future__ import annotations
import hashlib, json
from pathlib import Path

ARTIFACT=Path("docs/strategy-research/generation-3/143-generation-3-historical-runtime-ingress-implementation.json")
RESULT=Path("results/strategy_research/generation_3/historical_evaluation_result.json")
def _load(): return json.loads(ARTIFACT.read_text())
def _identity(d):
    m=dict(d); m.pop("historical_runtime_ingress_implementation_identity")
    return "sha256:"+hashlib.sha256(json.dumps(m,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def test_m143_identity_source_and_implementation_bytes() -> None:
    d=_load(); assert d["historical_runtime_ingress_implementation_identity"]==_identity(d)
    assert d["source_m142_identity"]=="sha256:8bbc7cc200e09a9b0937f40ecf9a1f268947e4ce06923e8582e8f4495d5d435c"
    assert d["implementation_sha256"]=="sha256:"+hashlib.sha256(Path(d["implementation_path"]).read_bytes()).hexdigest()

def test_m143_is_synthetic_only_and_runtime_closed() -> None:
    d=_load(); assert d["synthetic_tdd_only"] is True
    assert d["production_historical_runtime_invoked"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["m139_authorization_consumed"] is False
    assert d["historical_pnl_inspected"] is False
    assert d["trade_counts_inspected"] is False
    assert d["canonical_historical_result_created"] is False
    assert not RESULT.exists()
