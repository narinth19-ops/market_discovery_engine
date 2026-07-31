from __future__ import annotations

import inspect

import pytest

import src.research.analysis.publication_package_contract as contract
from src.research.analysis.publication_package_contract import (
    ARTIFACT_SPECIFICATIONS,
    MANIFEST_KEYS,
    PUBLICATION_PACKAGE_VERSION,
    PUBLICATION_ROOT_KEYS,
    SERIALIZED_PUBLICATION_CONTRACT_VERSION,
    canonical_json,
    manifest_document,
    parse_canonical_json,
)
from src.research.analysis.publication_package_builder import (
    PublicationPackageBuilder,
)
from tests.research.analysis.test_publication_package_builder import (
    NAMES,
    _serialized,
)


def test_contract_freezes_versions_and_exact_artifact_inventory() -> None:
    assert PUBLICATION_PACKAGE_VERSION == 1
    assert SERIALIZED_PUBLICATION_CONTRACT_VERSION == 1
    assert len(ARTIFACT_SPECIFICATIONS) == 9
    assert tuple(value.ordinal for value in ARTIFACT_SPECIFICATIONS) == tuple(
        range(9)
    )
    assert tuple(
        value.logical_name for value in ARTIFACT_SPECIFICATIONS
    ) == NAMES
    assert tuple(
        value.media_type for value in ARTIFACT_SPECIFICATIONS
    ) == (
        ("text/csv; charset=utf-8",) * 6
        + ("application/json; charset=utf-8",) * 3
    )


def test_contract_freezes_exact_json_schemas() -> None:
    assert MANIFEST_KEYS == frozenset(
        {
            "publication_package_version",
            "serialized_publication_contract_version",
            "publication_schema_version",
            "publication_identity_contract_version",
            "manifest_identity_contract_version",
            "manifest_identity",
            "publication_aggregate_identity",
            "source_reconciled_registry_identity",
            "artifact_count",
            "artifacts",
        }
    )
    assert PUBLICATION_ROOT_KEYS == frozenset(
        {
            "publication_aggregate_identity",
            "source_reconciled_registry_identity",
            "publication_schema_version",
            "identity_contract_version",
            "member_identities",
            "disposition_identities",
            "relationship_identities",
            "evidence_reference_identities",
            "evidence_binding_identities",
            "binding_member_identities",
            "publication_summary_identity",
            "publication_provenance_identity",
        }
    )


@pytest.mark.parametrize(
    "content",
    (
        b"\xef\xbb\xbf{}\n",
        b'{"a":1,"a":2}\n',
        b'{"a":NaN}\n',
        b'{\n  "a": 1\n}\n',
        b"\xff\n",
    ),
)
def test_strict_json_rejects_bom_duplicates_nonfinite_and_noncanonical(
    content: bytes,
) -> None:
    with pytest.raises(ValueError):
        parse_canonical_json(
            content,
            required_keys=frozenset({"a"}),
            document_name="test.json",
        )


def test_canonical_json_round_trip_and_manifest_projection() -> None:
    value = {"é": [1, "two"], "a": True}
    encoded = canonical_json(value)
    assert parse_canonical_json(
        encoded,
        required_keys=frozenset(value),
        document_name="test.json",
    ) == value

    package = PublicationPackageBuilder().build(_serialized())
    assert canonical_json(manifest_document(package.manifest)) == (
        package.manifest_json
    )


def test_contract_has_no_identity_or_filesystem_authority() -> None:
    source = inspect.getsource(contract)
    assert "compute_research_run_id" not in source
    assert "hashlib" not in source
    assert "pathlib" not in source
    assert "open(" not in source
