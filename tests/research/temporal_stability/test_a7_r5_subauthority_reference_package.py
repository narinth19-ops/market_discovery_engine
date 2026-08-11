"""RED contract for immutable A7 r5 subauthority closure."""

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
    "reconciliation_semantics_closure_r4_ff5c553_edbdf930"
)
GLOB = (
    "generation_2_temporal_stability_"
    "reconciliation_semantics_closure_r5_ff5c553_*"
)
UPSTREAM_IDENTITY = (
    "sha256:"
    "edbdf930aa9cb40f0fa03215faa8994ad2b6b202a945ff201e0ea36ff54b103e"
)
OUTPUT_IDENTITY = (
    "sha256:"
    "bd401765dc579ca3332a8103fcbe610df1360953b94290ded72a3e779406d144"
)
SYMBOLS = (
    "CANDIDATE_GRAMMAR",
    "FAMILY_ENUM",
    "FAMILY_MAPPING_AUTHORITY",
)
REVISED = {
    "a7_registry_transcription_closure.json",
    "a7_registry_transcription_closure_verification.json",
    "authority_revision.json",
    "final_architecture_review.json",
    "independent_implementation_review.json",
    "closure_summary.md",
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def package() -> Path:
    matches = tuple(sorted(RESULTS.glob(GLOB)))
    assert len(matches) == 1
    assert matches[0].is_dir()
    return matches[0]


def test_r5_package_and_manifest_are_exact(package: Path) -> None:
    assert len(tuple(package.iterdir())) == 35
    manifest = _json(package / "authority_manifest.json")
    entries = manifest["entries"]

    assert tuple(manifest) == (
        "authority_package_version",
        "package_identity",
        "upstream_package_identity",
        "entries",
    )
    assert manifest["authority_package_version"] == 5
    assert manifest["upstream_package_identity"] == UPSTREAM_IDENTITY
    assert len(entries) == 34

    preimage = {
        "identity_contract": "MDE_A7_AUTHORITY_PACKAGE_V1",
        "package_version": 5,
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
    assert package.name.endswith("_" + expected[7:15])
    assert "authority_manifest.json" not in {
        entry["relative_path"] for entry in entries
    }
    assert all(
        entry["byte_count"]
        == len((package / entry["relative_path"]).read_bytes())
        and entry["sha256"] == _sha(package / entry["relative_path"])
        for entry in entries
    )


def test_r5_lineage_partition_is_exact(package: Path) -> None:
    entries = _json(package / "authority_manifest.json")["entries"]
    assert sum(
        value["disposition"] == "COPIED_BYTE_IDENTICAL"
        for value in entries
    ) == 27
    assert sum(
        value["disposition"] == "REVISED"
        for value in entries
    ) == 6
    assert sum(
        value["disposition"] == "NEW"
        for value in entries
    ) == 1

    for entry in entries:
        name = entry["relative_path"]
        if name in REVISED:
            assert entry["disposition"] == "REVISED"
            assert entry["upstream_sha256"] == _sha(UPSTREAM / name)
            assert entry["sha256"] != entry["upstream_sha256"]
        elif name == "subauthority_reference_closure.json":
            assert entry["disposition"] == "NEW"
            assert entry["upstream_sha256"] is None
        else:
            assert entry["disposition"] == "COPIED_BYTE_IDENTICAL"
            assert entry["sha256"] == _sha(UPSTREAM / name)
            assert (
                package / name
            ).read_bytes() == (UPSTREAM / name).read_bytes()


def test_all_parent_and_selector_bindings_are_exact(package: Path) -> None:
    document = _json(
        package / "a7_registry_transcription_closure.json"
    )
    bindings = {
        item["symbol"]: item
        for item in document["authority_reference_bindings"]
    }
    upstream = {
        item["symbol"]: item
        for item in _json(
            UPSTREAM / "a7_registry_transcription_closure.json"
        )["authority_reference_bindings"]
    }

    for symbol in SYMBOLS:
        revised = bindings[symbol]
        prior = upstream[symbol]
        assert revised["reference"]["authority_identity"] == OUTPUT_IDENTITY
        assert revised["reference_class"] == prior["reference_class"]
        assert revised["reference"]["selector_kind"] == (
            prior["reference"]["selector_kind"]
        )
        assert revised["reference"]["selector_value"] == (
            prior["reference"]["selector_value"]
        )

    kind_to_file = {
        "MDE_A7_LEDGER_PRIMITIVE_BINDINGS":
            "a7_ledger_primitive_bindings.json",
        "MDE_A7_RESOURCE_POLICY": "a7_resource_policy.json",
        "MDE_A7_OUTPUT_SHAPE_OWNER_DECISIONS":
            "a7_output_shape_owner_decisions.json",
        "MDE_A7_SEMANTIC_CORE": "a7_semantic_core.json",
        "MDE_A7_CLOSED_PRIMITIVE_CONTRACTS":
            "closed_primitive_contracts.json",
    }
    for binding in bindings.values():
        reference = binding["reference"]
        filename = kind_to_file.get(reference["authority_kind"])
        if filename is not None:
            assert reference["authority_identity"] == (
                "sha256:" + _sha(package / filename)
            )


def test_r5_closure_is_narrow_and_invariant(package: Path) -> None:
    closure = _json(package / "subauthority_reference_closure.json")
    assert closure["root_cause"] == (
        "R4_WHOLE_AUTHORITY_UPDATED_WITHOUT_SELECTOR_BOUND_REFERENCES"
    )
    assert tuple(closure["corrected_symbols"]) == SYMBOLS
    assert closure["replaced_only_parent_authority_identity"] is True
    assert closure["r4_package_modified"] is False
    assert all(
        value is False
        for value in closure["scientific_invariance"].values()
    )
