"""RED contract for the immutable A7 r4 transitive authority package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results"
UPSTREAM = (
    RESULTS
    / "generation_2_temporal_stability_"
    "reconciliation_semantics_closure_r3_ff5c553_e3f7e3a0"
)
PACKAGE_GLOB = (
    "generation_2_temporal_stability_"
    "reconciliation_semantics_closure_r4_ff5c553_*"
)
UPSTREAM_IDENTITY = (
    "sha256:"
    "e3f7e3a065670d28798cb8711da2b5a2eb7b97326978d9826172848cd53b66a9"
)
MANIFEST_AUTHORITY_IDENTITY = (
    "sha256:"
    "7d6f3460f66fb2dc9f692abb57a67cf354b6733972496be54e0406b9802e5b91"
)
PRIMITIVE_ID = "LOAD_VALIDATED_MANIFEST_TREE"

REVISED_FILES = (
    "a7_resource_policy.json",
    "a7_resource_policy_verification.json",
    "a7_output_shape_owner_decisions.json",
    "a7_output_shape_owner_decisions_verification.json",
    "a7_semantic_core.json",
    "a7_semantic_core_verification.json",
    "closed_primitive_contracts.json",
    "closed_primitive_contracts_verification.json",
    "a7_registry_transcription_closure.json",
    "a7_registry_transcription_closure_verification.json",
    "authority_revision.json",
    "final_architecture_review.json",
    "independent_implementation_review.json",
    "closure_summary.md",
)
NEW_TRACKED_FILE = "transitive_authority_closure.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def authority_package() -> Path:
    packages = tuple(sorted(RESULTS.glob(PACKAGE_GLOB)))
    assert len(packages) == 1
    assert packages[0].is_dir()
    return packages[0]


def test_exactly_one_r4_authority_package_exists(
    authority_package: Path,
) -> None:
    assert authority_package.name.startswith(
        "generation_2_temporal_stability_"
        "reconciliation_semantics_closure_r4_ff5c553_"
    )
    assert len(tuple(authority_package.iterdir())) == 34


def test_authority_manifest_is_reproducible_and_self_excluding(
    authority_package: Path,
) -> None:
    manifest = _json(authority_package / "authority_manifest.json")

    assert tuple(manifest) == (
        "authority_package_version",
        "package_identity",
        "upstream_package_identity",
        "entries",
    )
    assert manifest["authority_package_version"] == 4
    assert manifest["upstream_package_identity"] == UPSTREAM_IDENTITY

    entries = manifest["entries"]
    assert len(entries) == 33
    assert tuple(entry["relative_path"] for entry in entries) == tuple(
        sorted(entry["relative_path"] for entry in entries)
    )
    assert "authority_manifest.json" not in {
        entry["relative_path"] for entry in entries
    }

    preimage = {
        "identity_contract": "MDE_A7_AUTHORITY_PACKAGE_V1",
        "package_version": 4,
        "upstream_package_identity": UPSTREAM_IDENTITY,
        "tracked_entries": entries,
    }
    canonical = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    expected = "sha256:" + hashlib.sha256(canonical).hexdigest()

    assert manifest["package_identity"] == expected
    assert authority_package.name.endswith("_" + expected[7:15])

    for entry in entries:
        assert tuple(entry) == (
            "relative_path",
            "byte_count",
            "sha256",
            "disposition",
            "upstream_sha256",
        )
        artifact = authority_package / entry["relative_path"]
        assert entry["byte_count"] == len(artifact.read_bytes())
        assert entry["sha256"] == _sha256(artifact)


def test_lineage_partition_is_exact(
    authority_package: Path,
) -> None:
    manifest = _json(authority_package / "authority_manifest.json")
    entries = {
        entry["relative_path"]: entry
        for entry in manifest["entries"]
    }

    assert len([
        entry for entry in entries.values()
        if entry["disposition"] == "COPIED_BYTE_IDENTICAL"
    ]) == 18
    assert len([
        entry for entry in entries.values()
        if entry["disposition"] == "REVISED"
    ]) == 14
    assert len([
        entry for entry in entries.values()
        if entry["disposition"] == "NEW"
    ]) == 1

    for name, entry in entries.items():
        if name in REVISED_FILES:
            assert entry["disposition"] == "REVISED"
            assert entry["upstream_sha256"] == _sha256(UPSTREAM / name)
            assert entry["sha256"] != entry["upstream_sha256"]
        elif name == NEW_TRACKED_FILE:
            assert entry["disposition"] == "NEW"
            assert entry["upstream_sha256"] is None
        else:
            assert entry["disposition"] == "COPIED_BYTE_IDENTICAL"
            assert entry["upstream_sha256"] == _sha256(UPSTREAM / name)
            assert entry["sha256"] == entry["upstream_sha256"]
            assert (
                authority_package / name
            ).read_bytes() == (UPSTREAM / name).read_bytes()


def test_transitive_parent_identity_chain_is_exact(
    authority_package: Path,
) -> None:
    identities = {
        "ledger": "sha256:" + _sha256(
            authority_package / "a7_ledger_primitive_bindings.json"
        ),
        "resource": "sha256:" + _sha256(
            authority_package / "a7_resource_policy.json"
        ),
        "output": "sha256:" + _sha256(
            authority_package / "a7_output_shape_owner_decisions.json"
        ),
        "semantic": "sha256:" + _sha256(
            authority_package / "a7_semantic_core.json"
        ),
    }

    resource = _json(
        authority_package / "a7_resource_policy.json"
    )
    assert resource["ledger_binding_authority_reference"][
        "authority_identity"
    ] == identities["ledger"]

    output = _json(
        authority_package / "a7_output_shape_owner_decisions.json"
    )
    assert output["ledger_binding_authority_reference"][
        "identity"
    ] == identities["ledger"]
    assert output["resource_policy_authority_reference"][
        "identity"
    ] == identities["resource"]

    semantic = _json(
        authority_package / "a7_semantic_core.json"
    )
    assert semantic["ledger_binding_authority_reference"][
        "identity"
    ] == identities["ledger"]
    assert semantic["resource_policy_authority_reference"][
        "identity"
    ] == identities["resource"]
    assert semantic["output_shape_authority_reference"][
        "identity"
    ] == identities["output"]

    contracts = _json(
        authority_package / "closed_primitive_contracts.json"
    )
    assert contracts["ledger_binding_authority_reference"][
        "identity"
    ] == identities["ledger"]
    assert contracts["resource_policy_authority_reference"][
        "identity"
    ] == identities["resource"]
    assert contracts["output_shape_authority_reference"][
        "identity"
    ] == identities["output"]
    assert contracts["semantic_core_authority_reference"][
        "identity"
    ] == identities["semantic"]


def test_transcription_closes_new_symbol_and_consumers(
    authority_package: Path,
) -> None:
    document = _json(
        authority_package / "a7_registry_transcription_closure.json"
    )
    bindings = {
        item["symbol"]: item
        for item in document["authority_reference_bindings"]
    }

    manifest = bindings["A1_S21_MANIFEST_CONTRACT_AUTHORITY"]
    assert manifest["reference_class"] == "STANDALONE_AUTHORITY"
    assert manifest["reference"]["authority_identity"] == (
        MANIFEST_AUTHORITY_IDENTITY
    )
    assert manifest["reference"]["authority_version"] == 1
    assert manifest["consumer_primitives"] == [PRIMITIVE_ID]

    for symbol in ("LEDGER_BINDING", "RESOURCE_POLICY"):
        assert PRIMITIVE_ID in bindings[symbol]["consumer_primitives"]

    coverage = document["coverage"]
    assert coverage["primitive_normative_authority_symbols"] == 14
    assert coverage[
        "primitive_normative_authority_symbols_resolved"
    ] == 14
    assert coverage["parameter_only_authority_symbols"] == 1
    assert coverage["parameter_only_authority_symbols_resolved"] == 1
    assert coverage["total_authority_reference_bindings"] == 15
    assert coverage["fallback_authority_bindings"] == 0
    assert coverage["fabricated_identities"] == 0
    assert coverage["unresolved_selectors"] == 0


def test_transcription_parent_bindings_match_actual_r4_bytes(
    authority_package: Path,
) -> None:
    document = _json(
        authority_package / "a7_registry_transcription_closure.json"
    )
    bindings = {
        item["symbol"]: item
        for item in document["authority_reference_bindings"]
    }
    expected = {
        "LEDGER_BINDING": "a7_ledger_primitive_bindings.json",
        "RESOURCE_POLICY": "a7_resource_policy.json",
        "OUTPUT_SHAPE": "a7_output_shape_owner_decisions.json",
        "SEMANTIC_CORE": "a7_semantic_core.json",
    }

    for symbol, filename in expected.items():
        assert bindings[symbol]["reference"]["authority_identity"] == (
            "sha256:" + _sha256(authority_package / filename)
        )


def test_closure_records_root_cause_and_scientific_invariance(
    authority_package: Path,
) -> None:
    closure = _json(
        authority_package / "transitive_authority_closure.json"
    )

    assert closure["root_cause"] == (
        "R3_TRANSITIVE_AUTHORITY_REFERENCES_NOT_RECOMPUTED"
    )
    assert closure["missing_symbol_closed"] is True
    assert closure["acyclic_reference_chain_recomputed"] is True
    assert closure["r3_package_modified"] is False
    assert all(
        value is False
        for value in closure["scientific_invariance"].values()
    )
