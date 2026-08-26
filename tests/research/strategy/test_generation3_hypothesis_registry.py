from pathlib import Path
import hashlib
import json


PATH = Path(
    "docs/strategy-research/generation-3/"
    "04-generation-3-hypothesis-registry.json"
)


def _load():
    return json.loads(PATH.read_text())


def test_generation3_registry_has_exact_family_size() -> None:
    d = _load()

    assert d["stage1_candidate_count"] == 49
    assert d["stage2_candidate_count"] == 11
    assert len(d["records"]) == 11


def test_generation3_registry_has_unique_ids_and_signatures() -> None:
    d = _load()

    ids = [r["generation3_candidate_id"] for r in d["records"]]
    signatures = [
        tuple(r["semantic_signature"])
        for r in d["records"]
    ]

    assert len(ids) == len(set(ids)) == 11
    assert len(signatures) == len(set(signatures)) == 11


def test_generation3_registry_execution_remains_unresolved() -> None:
    d = _load()

    assert d["generation3_execution_contract"] == "NOT_YET_FROZEN"
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"

    for r in d["records"]:
        assert r["direction"] == "UNRESOLVED"
        assert r["execution_semantics"] == "UNRESOLVED"
        assert r["historical_evaluation_authorized"] is False


def test_generation3_registry_identity_recomputes_exactly() -> None:
    d = _load()

    payload = {
        "schema_version": d["schema_version"],
        "records": d["records"],
    }

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    observed = "sha256:" + hashlib.sha256(encoded).hexdigest()

    assert observed == d["registry_identity"]


def test_generation3_registry_uses_only_frozen_source_identities() -> None:
    d = _load()

    assert d["source_canonical_patterns_identity"] == (
        "sha256:"
        "7e9c4c55bd555c1469cb996db852fe9e83d84f564f02d4cc03b752bc8205c785"
    )

    assert d["source_canonical_clusters_identity"] == (
        "sha256:"
        "2226165d68e15f2daaf2a9b70c9c47a8c781d20eef6ac865d9c21c45c65d09d4"
    )
