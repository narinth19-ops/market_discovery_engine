"""RED contract for the versioned A7 manifest-bridge authority package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest


REPOSITORY = Path(__file__).resolve().parents[3]
RESULTS = REPOSITORY / "results"
UPSTREAM = (
    RESULTS
    / "generation_2_temporal_stability_reconciliation_semantics_closure_r2_ff5c553"
)
PACKAGE_GLOB = (
    "generation_2_temporal_stability_"
    "reconciliation_semantics_closure_r3_ff5c553_*"
)
UPSTREAM_INVENTORY_IDENTITY = (
    "sha256:"
    "a98935cfbd9226c2ff9494a91169470dc0066d277149c3ac57cc8ef4ef471e97"
)
MANIFEST_AUTHORITY_IDENTITY = (
    "sha256:"
    "7d6f3460f66fb2dc9f692abb57a67cf354b6733972496be54e0406b9802e5b91"
)
PRIMITIVE_ID = "LOAD_VALIDATED_MANIFEST_TREE"

COPIED_FILES = (
    "acquisition_envelopes.json",
    "canonical_candidate_grammar.ebnf",
    "canonical_candidate_grammar.json",
    "canonical_candidate_test_vectors.json",
    "duplicate_check_field_contracts.json",
    "ledger_source_schema_coverage.json",
    "markdown_slot_bindings.json",
    "package_tree_contract.json",
    "source_schema_registry.json",
)
REVISED_FILES = (
    "a7_ledger_primitive_bindings.json",
    "a7_ledger_primitive_bindings_verification.json",
    "a7_output_shape_owner_decisions.json",
    "a7_output_shape_owner_decisions_verification.json",
    "a7_registry_transcription_closure.json",
    "a7_registry_transcription_closure_verification.json",
    "a7_resource_policy.json",
    "a7_resource_policy_verification.json",
    "a7_semantic_core.json",
    "a7_semantic_core_verification.json",
    "ambiguity_closure_matrix.json",
    "closed_primitive_contracts.json",
    "closed_primitive_contracts_verification.json",
    "closure_summary.md",
    "expanded_ledger_graphs.json",
    "independent_implementation_review.json",
    "missing_decision_register.json",
    "owner_decision_integration_report.json",
    "primitive_parameter_examples.json",
    "primitive_parameter_schemas.json",
)
NEW_FILES = (
    "a7_manifest_bridge_closure.json",
    "authority_revision.json",
    "final_architecture_review.json",
    "authority_manifest.json",
)
AFFECTED_RECONCILIATIONS = (
    "RECON_039",
    "RECON_056",
    "RECON_059",
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _walk(value: object):
    yield value
    if isinstance(value, dict):
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


@pytest.fixture(scope="module")
def authority_package() -> Path:
    packages = tuple(sorted(RESULTS.glob(PACKAGE_GLOB)))
    assert len(packages) == 1
    assert packages[0].is_dir()
    return packages[0]


def test_exactly_one_versioned_authority_package_exists(
    authority_package: Path,
) -> None:
    assert authority_package.name.startswith(
        "generation_2_temporal_stability_"
        "reconciliation_semantics_closure_r3_ff5c553_"
    )


def test_authority_package_has_exact_inventory(
    authority_package: Path,
) -> None:
    observed = tuple(sorted(
        path.name
        for path in authority_package.iterdir()
        if path.is_file()
    ))
    expected = tuple(sorted(
        COPIED_FILES + REVISED_FILES + NEW_FILES
    ))

    assert observed == expected
    assert len(observed) == 33
    assert all(path.is_file() for path in authority_package.iterdir())


def test_authority_manifest_is_self_excluding_and_reproducible(
    authority_package: Path,
) -> None:
    manifest = _json(authority_package / "authority_manifest.json")

    assert tuple(manifest) == (
        "authority_package_version",
        "package_identity",
        "upstream_inventory_identity",
        "entries",
    )
    assert manifest["authority_package_version"] == 3
    assert manifest["upstream_inventory_identity"] == (
        UPSTREAM_INVENTORY_IDENTITY
    )

    entries = manifest["entries"]
    assert type(entries) is list
    assert len(entries) == 32
    assert tuple(entry["relative_path"] for entry in entries) == tuple(
        sorted(entry["relative_path"] for entry in entries)
    )
    assert "authority_manifest.json" not in {
        entry["relative_path"] for entry in entries
    }

    preimage = {
        "identity_contract": "MDE_A7_AUTHORITY_PACKAGE_V1",
        "package_version": 3,
        "upstream_inventory_identity": UPSTREAM_INVENTORY_IDENTITY,
        "tracked_entries": entries,
    }
    canonical = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    expected_identity = (
        "sha256:" + hashlib.sha256(canonical).hexdigest()
    )

    assert manifest["package_identity"] == expected_identity
    assert authority_package.name.endswith(
        "_" + expected_identity[7:15]
    )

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


def test_copy_revision_and_new_lineage_is_exact(
    authority_package: Path,
) -> None:
    manifest = _json(authority_package / "authority_manifest.json")
    entries = {
        entry["relative_path"]: entry
        for entry in manifest["entries"]
    }

    for relative_path in COPIED_FILES:
        entry = entries[relative_path]
        upstream_sha256 = _sha256(UPSTREAM / relative_path)
        assert entry["disposition"] == "COPIED_BYTE_IDENTICAL"
        assert entry["upstream_sha256"] == upstream_sha256
        assert entry["sha256"] == upstream_sha256
        assert (
            authority_package / relative_path
        ).read_bytes() == (UPSTREAM / relative_path).read_bytes()

    for relative_path in REVISED_FILES:
        entry = entries[relative_path]
        upstream_sha256 = _sha256(UPSTREAM / relative_path)
        assert entry["disposition"] == "REVISED"
        assert entry["upstream_sha256"] == upstream_sha256
        assert entry["sha256"] != upstream_sha256

    for relative_path in NEW_FILES[:-1]:
        entry = entries[relative_path]
        assert entry["disposition"] == "NEW"
        assert entry["upstream_sha256"] is None


def test_closed_primitive_contract_is_exact(
    authority_package: Path,
) -> None:
    document = _json(
        authority_package / "closed_primitive_contracts.json"
    )
    contracts = document["primitive_contracts"]

    assert len(contracts) == 32
    matches = [
        contract
        for contract in contracts
        if contract["primitive_id"] == PRIMITIVE_ID
    ]
    assert len(matches) == 1
    contract = matches[0]

    assert contract["ordered_parameters"] == []
    assert contract["ordered_input_contracts"] == [
        "VALIDATED_FUTURE_PACKAGE_OBSERVATION"
    ]
    assert contract["output_contract"] == (
        "VALIDATED_MANIFEST_TREE"
    )
    assert contract["output_schema_rule"] == (
        "A1_S21_MANIFEST_CONTRACT_AUTHORITY"
    )
    assert contract["resource_policy_binding"] == PRIMITIVE_ID
    assert contract["allowed_failures"] == [
        "CONTRACT_UNAVAILABLE",
        "INPUT_TYPE_FAILURE",
        "CARDINALITY_FAILURE",
        "VALUE_FAILURE",
        "CONFLICT_FAILURE",
        "UNSUPPORTED_EVIDENCE",
        "RESOURCE_LIMIT_FAILURE",
    ]


def test_parameter_resource_and_output_owner_authorities_are_closed(
    authority_package: Path,
) -> None:
    for filename in (
        "primitive_parameter_schemas.json",
        "primitive_parameter_examples.json",
    ):
        matches = [
            value
            for value in _walk(_json(authority_package / filename))
            if (
                isinstance(value, dict)
                and value.get("primitive_id") == PRIMITIVE_ID
            )
        ]
        assert len(matches) == 1

    resource_matches = [
        value
        for value in _walk(
            _json(authority_package / "a7_resource_policy.json")
        )
        if (
            isinstance(value, dict)
            and value.get("primitive_id") == PRIMITIVE_ID
        )
    ]
    assert len(resource_matches) == 1
    assert resource_matches[0]["capacity_field"] == (
        "max_single_byte_value"
    )
    assert resource_matches[0]["fail_before_materialization"] is True
    assert resource_matches[0]["partial_output_permitted"] is False

    owner = _json(
        authority_package / "a7_output_shape_owner_decisions.json"
    )["manifest_comparison_semantics"]
    assert owner["stronger_state_kind"] == "ValidatedManifestTree"
    assert owner["validated_manifest_tree_constructor"] == PRIMITIVE_ID
    assert owner["raw_manifest_parsing_inside_comparison_permitted"] is False


def test_exact_three_graph_and_ledger_bindings_are_revised(
    authority_package: Path,
) -> None:
    graphs = _json(
        authority_package / "expanded_ledger_graphs.json"
    )["items"]
    observed_graphs = []

    for item in graphs:
        matches = [
            node
            for node in item["exact_primitive_nodes"]
            if node["primitive_id"] == PRIMITIVE_ID
        ]
        if matches:
            assert len(matches) == 1
            node = matches[0]
            assert node["node_id"] == (
                "n02_load_validated_manifest_tree"
            )
            assert node["ordered_inputs"] == ["source:manifest"]
            assert node["output_binding"] == "v02"
            observed_graphs.append(item["ledger_item_id"])

    assert tuple(observed_graphs) == AFFECTED_RECONCILIATIONS

    bindings = _json(
        authority_package / "a7_ledger_primitive_bindings.json"
    )["node_bindings"]
    observed_bindings = []

    for binding in bindings:
        if binding["primitive_id"] == PRIMITIVE_ID:
            assert binding["node_id"] == (
                "n02_load_validated_manifest_tree"
            )
            input_binding = binding["ordered_input_bindings"][0]
            assert input_binding["binding_kind"] == (
                "A1_VALIDATED_FUTURE_PACKAGE"
            )
            assert input_binding["expected_stronger_state_kind"] == (
                "VALIDATED_FUTURE_PACKAGE_OBSERVATION"
            )
            assert input_binding["required_source_contract_id"] == "S21"
            observed_bindings.append(binding["reconciliation_id"])

    assert tuple(observed_bindings) == AFFECTED_RECONCILIATIONS


def test_bridge_closure_records_identity_and_scientific_invariance(
    authority_package: Path,
) -> None:
    closure = _json(
        authority_package / "a7_manifest_bridge_closure.json"
    )

    assert closure["a1_authority_checkpoint"][
        "manifest_contract_authority_identity"
    ] == MANIFEST_AUTHORITY_IDENTITY
    assert closure["primitive_contract"]["primitive_id"] == PRIMITIVE_ID
    assert closure["graph_revision"][
        "graph_identities_recomputed"
    ] is True
    assert closure["graph_revision"][
        "node_semantic_identity_preserved"
    ] is False
    assert all(
        value is False
        for value in closure["scientific_invariance"].values()
    )
