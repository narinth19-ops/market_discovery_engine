from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path("docs/strategy-research/generation-3/107-generation-3-direction-discovery-runtime-identity-freeze.json")
RESULT = Path("results/strategy_research/generation_3/direction_discovery_result.json")

def _load() -> dict[str, object]: return json.loads(ARTIFACT.read_text())
def _sha(path: str) -> str: return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()
def _identity(d: dict[str, object]) -> str:
    material = dict(d); material.pop("runtime_identity_freeze_identity")
    return "sha256:" + hashlib.sha256(json.dumps(material, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def test_identity_lineage_and_sources_are_byte_bound() -> None:
    d = _load()
    assert d["runtime_identity_freeze_identity"] == _identity(d)
    assert d["source_m106_identity"] == "sha256:498beab5e60a2efd154b6cb9633389592d0b42e5cd61fe2849a86c560ac00b9c"
    for path, identity in d["runtime_implementation_identities"].items():
        assert _sha(path) == identity

def test_input_manifests_and_destination_are_frozen() -> None:
    d = _load()
    assert d["observation_input_manifest_authority"] == "M96_AND_M97_BYTE_BOUND_2015_2025"
    assert d["raw_price_input_manifest_authority"] == "M97_2016_2025_PLUS_M105_2026_ENDPOINT_ONLY"
    assert d["canonical_result_destination"] == "results/strategy_research/generation_3/direction_discovery_result.json"
    assert d["one_shot_no_overwrite"] is True

def test_production_remains_uninvoked() -> None:
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["production_forward_returns_materialized"] is False
    assert not RESULT.exists()
    assert d["terminal_disposition"] == "DIRECTION_DISCOVERY_RUNTIME_IDENTITIES_FROZEN_EXECUTION_AUTHORIZATION_REQUIRED"
