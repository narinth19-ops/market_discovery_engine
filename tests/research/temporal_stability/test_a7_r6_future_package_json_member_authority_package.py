"""RED contract for immutable A7 r6 future-package JSON-member authority."""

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
      "reconciliation_semantics_closure_"
      "r5_ff5c553_1b8ed232"
)

GLOB = (
    "generation_2_temporal_stability_"
    "reconciliation_semantics_closure_"
    "r6_ff5c553_*"
)

UPSTREAM_IDENTITY = (
    "sha256:"
    "1b8ed232d41300ca8815971289330856"
    "effcae1f8ac5e102d5b7c78716ccbbc0"
)

PRIMITIVE_ID = (
    "LOAD_VALIDATED_FUTURE_PACKAGE_JSON_MEMBER"
)

AFFECTED_RECONCILIATION = "RECON_033"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path: Path) -> dict:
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
def package() -> Path:
    matches = tuple(sorted(RESULTS.glob(GLOB)))
    assert len(matches) == 1
    assert matches[0].is_dir()
    return matches[0]


def test_r6_is_new_immutable_successor_of_r5(
    package: Path,
) -> None:
    assert package != UPSTREAM
    assert UPSTREAM.is_dir()

    manifest = _json(package / "authority_manifest.json")

    assert manifest["authority_package_version"] == 6
    assert manifest["upstream_package_identity"] == (
        UPSTREAM_IDENTITY
    )

    entries = manifest["entries"]

    preimage = {
        "identity_contract": "MDE_A7_AUTHORITY_PACKAGE_V1",
        "package_version": 6,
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

    expected_identity = (
        "sha256:"
        + hashlib.sha256(canonical).hexdigest()
    )

    assert manifest["package_identity"] == expected_identity
    assert package.name.endswith(
        "_" + expected_identity[7:15]
    )

    assert "authority_manifest.json" not in {
        entry["relative_path"]
        for entry in entries
    }

    for entry in entries:
        artifact = package / entry["relative_path"]
        assert artifact.is_file()
        assert entry["byte_count"] == len(
            artifact.read_bytes()
        )
        assert entry["sha256"] == _sha(artifact)


def test_r6_revision_declares_exact_new_primitive(
    package: Path,
) -> None:
    revision = _json(package / "authority_revision.json")

    assert revision["authority_package_version"] == 6

    primitive_revision = revision[
        "authority_revision_v6"
    ]

    assert primitive_revision["revision"] == (
        "FUTURE_PACKAGE_JSON_MEMBER_PRIMITIVE_CLOSURE"
    )
    assert primitive_revision[
        "upstream_package_identity"
    ] == UPSTREAM_IDENTITY
    assert primitive_revision[
        "added_primitive_id"
    ] == PRIMITIVE_ID
    assert primitive_revision[
        "scientific_change"
    ] is False

    inventory = primitive_revision[
        "primitive_inventory"
    ]
    assert inventory["upstream_count"] == 32
    assert inventory["revised_count"] == 33
    assert inventory["added_primitive_id"] == PRIMITIVE_ID


def test_r6_closed_primitive_inventory_adds_exactly_one(
    package: Path,
) -> None:
    upstream = _json(
        UPSTREAM / "closed_primitive_contracts.json"
    )
    revised = _json(
        package / "closed_primitive_contracts.json"
    )

    upstream_order = upstream["primitive_order"]
    revised_order = revised["primitive_order"]

    assert len(upstream_order) == 32
    assert len(revised_order) == 33

    assert [
        value
        for value in revised_order
        if value != PRIMITIVE_ID
    ] == upstream_order

    assert revised_order.count(PRIMITIVE_ID) == 1

    contracts = revised["primitive_contracts"]
    matches = [
        contract
        for contract in contracts
        if contract["primitive_id"] == PRIMITIVE_ID
    ]

    assert len(matches) == 1
    contract = matches[0]

    assert contract["contract_version"] == 1
    assert contract["semantic_family"] == "LOAD"
    assert contract["ordered_parameters"] == []
    assert contract["ordered_input_contracts"] == [
        "VALIDATED_FUTURE_PACKAGE_OBSERVATION"
    ]
    assert contract["output_contract"] == "JSON_OBJECT"
    assert contract["output_schema_rule"] == (
        "A1_JSON_SCHEMA"
    )
    assert contract["determinism"] == (
        "DETERMINISTIC_WITH_AUTHORITY_QUALIFIED_EVIDENCE"
    )
    assert contract["evidence_requirement"] == (
        "AUTHORITY_QUALIFIED_INPUT"
    )

    assert contract["allowed_failures"] == [
        "CONTRACT_UNAVAILABLE",
        "INPUT_TYPE_FAILURE",
        "VALUE_FAILURE",
        "UNSUPPORTED_EVIDENCE",
    ]

    assert contract["historical_parameter_supersession"] == (
        "BINDING_AUTHORITY"
    )

    assert contract["invariants"] == [
        "EXACT_VALIDATED_FUTURE_PACKAGE_INPUT",
        "EXACT_JSON_MEMBER_ONLY",
        "NO_FILESYSTEM",
        "NO_NORMALIZATION",
        "NO_REPAIR",
        "NO_HIDDEN_COERCION",
    ]


def test_r6_does_not_broaden_load_json_typed(
    package: Path,
) -> None:
    upstream = {
        item["primitive_id"]: item
        for item in _json(
            UPSTREAM / "closed_primitive_contracts.json"
        )["primitive_contracts"]
    }

    revised = {
        item["primitive_id"]: item
        for item in _json(
            package / "closed_primitive_contracts.json"
        )["primitive_contracts"]
    }

    assert revised["LOAD_JSON_TYPED"] == (
        upstream["LOAD_JSON_TYPED"]
    )


def test_r6_revises_only_recon_033_loader_semantics(
    package: Path,
) -> None:
    upstream_items = {
        item["ledger_item_id"]: item
        for item in _json(
            UPSTREAM / "expanded_ledger_graphs.json"
        )["items"]
    }
    revised_items = {
        item["ledger_item_id"]: item
        for item in _json(
            package / "expanded_ledger_graphs.json"
        )["items"]
    }

    assert tuple(upstream_items) == tuple(revised_items)

    for reconciliation_id in upstream_items:
        if reconciliation_id != AFFECTED_RECONCILIATION:
            assert (
                revised_items[reconciliation_id]
                == upstream_items[reconciliation_id]
            )

    item = revised_items[AFFECTED_RECONCILIATION]

    nodes = item["exact_primitive_nodes"]

    matches = [
        node
        for node in nodes
        if node["primitive_id"] == PRIMITIVE_ID
    ]

    assert len(matches) == 2

    by_output = {
        node["output_binding"]: node
        for node in matches
    }

    assert set(by_output) == {"v01", "v02"}

    assert by_output["v01"]["ordered_inputs"] == [
        "source:inventory"
    ]
    assert by_output["v02"]["ordered_inputs"] == [
        "source:manifest"
    ]

    assert not any(
        node["primitive_id"] == "LOAD_JSON_TYPED"
        for node in nodes
        if node["output_binding"] in {"v01", "v02"}
    )


def test_r6_recon_033_a7_bindings_match_new_primitive(
    package: Path,
) -> None:
    bindings = _json(
        package / "a7_ledger_primitive_bindings.json"
    )["node_bindings"]

    matches = [
        value
        for value in bindings
        if (
            value["reconciliation_id"]
            == AFFECTED_RECONCILIATION
            and value["primitive_id"] == PRIMITIVE_ID
        )
    ]

    assert len(matches) == 2

    observed_sources = set()

    for binding in matches:
        assert len(binding["ordered_input_bindings"]) == 1

        source = binding["ordered_input_bindings"][0]

        assert source["binding_kind"] == (
            "A1_VALIDATED_FUTURE_PACKAGE"
        )
        assert source[
            "expected_stronger_state_kind"
        ] == "VALIDATED_FUTURE_PACKAGE_OBSERVATION"

        observed_sources.add(
            source["required_source_contract_id"]
        )

    assert observed_sources == {"S17", "S21"}


def test_r6_existing_manifest_bridge_is_unchanged(
    package: Path,
) -> None:
    for reconciliation_id in (
        "RECON_039",
        "RECON_056",
        "RECON_059",
    ):
        upstream_item = next(
            item
            for item in _json(
                UPSTREAM / "expanded_ledger_graphs.json"
            )["items"]
            if item["ledger_item_id"] == reconciliation_id
        )
        revised_item = next(
            item
            for item in _json(
                package / "expanded_ledger_graphs.json"
            )["items"]
            if item["ledger_item_id"] == reconciliation_id
        )

        assert revised_item == upstream_item

        assert any(
            node["primitive_id"]
            == "LOAD_VALIDATED_MANIFEST_TREE"
            for node in revised_item[
                "exact_primitive_nodes"
            ]
        )


def test_r6_closure_records_no_scientific_change(
    package: Path,
) -> None:
    matches = [
        value
        for value in _walk(
            _json(
                package
                / "future_package_json_member_closure.json"
            )
        )
        if (
            isinstance(value, dict)
            and value.get("primitive_id") == PRIMITIVE_ID
        )
    ]

    assert matches

    closure = _json(
        package
        / "future_package_json_member_closure.json"
    )

    assert closure["root_cause"] == (
        "RECON_033_SOURCE_STATE_INCOMPATIBLE_WITH_"
        "LOAD_JSON_TYPED_PHYSICAL_DATASET_CONTRACT"
    )

    assert closure["r5_package_modified"] is False

    assert all(
        value is False
        for value in closure[
            "scientific_invariance"
        ].values()
    )
