from __future__ import annotations

import json
from dataclasses import dataclass

from src.research.analysis.publication_package_domain import (
    PublicationManifest,
)


PUBLICATION_PACKAGE_VERSION = 1
SERIALIZED_PUBLICATION_CONTRACT_VERSION = 1

MANIFEST_KEYS = frozenset(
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
PUBLICATION_ROOT_KEYS = frozenset(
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
SUMMARY_KEYS = frozenset(
    {
        "publication_summary_identity",
        "source_reconciled_registry_identity",
        "member_count",
        "disposition_count",
        "relationship_count",
        "evidence_reference_count",
        "evidence_binding_count",
        "evidence_binding_member_count",
        "identity_contract_version",
    }
)
PROVENANCE_KEYS = frozenset(
    {
        "publication_provenance_identity",
        "source_reconciled_registry_identity",
        "registry_aggregate_identity",
        "authority_inventory_identity",
        "attested_reconciliation_identity",
        "publication_schema_version",
        "identity_contract_version",
    }
)


@dataclass(frozen=True)
class ArtifactSpecification:
    ordinal: int
    logical_name: str
    serialized_field_name: str
    media_type: str
    csv_header: tuple[str, ...] | None
    identity_column: str | None
    publication_inventory_key: str | None
    summary_count_key: str | None


ARTIFACT_SPECIFICATIONS = (
    ArtifactSpecification(
        0,
        "registry_members.csv",
        "registry_members_csv",
        "text/csv; charset=utf-8",
        (
            "registry_member_record_identity",
            "candidate_identity",
            "validation_authority_identity",
            "validation_record_identity",
            "membership_disposition",
            "provenance_identity",
        ),
        "registry_member_record_identity",
        "member_identities",
        "member_count",
    ),
    ArtifactSpecification(
        1,
        "dispositions.csv",
        "dispositions_csv",
        "text/csv; charset=utf-8",
        (
            "published_disposition_identity",
            "candidate_identity",
            "disposition",
            "disposition_authority_identity",
            "provenance_identity",
            "identity_contract_version",
        ),
        "published_disposition_identity",
        "disposition_identities",
        "disposition_count",
    ),
    ArtifactSpecification(
        2,
        "relationships.csv",
        "relationships_csv",
        "text/csv; charset=utf-8",
        (
            "registry_relationship_record_identity",
            "semantic_relationship_identity",
            "relationship_type",
            "semantic_key",
            "subject_candidate_identity",
            "object_identity",
            "relationship_authority_identity",
            "completeness_policy",
            "evidence_binding_identity",
        ),
        "registry_relationship_record_identity",
        "relationship_identities",
        "relationship_count",
    ),
    ArtifactSpecification(
        3,
        "evidence_references.csv",
        "evidence_references_csv",
        "text/csv; charset=utf-8",
        (
            "evidence_reference_identity",
            "evidence_authority_identity",
            "evidence_object_type",
            "evidence_object_key",
        ),
        "evidence_reference_identity",
        "evidence_reference_identities",
        "evidence_reference_count",
    ),
    ArtifactSpecification(
        4,
        "evidence_bindings.csv",
        "evidence_bindings_csv",
        "text/csv; charset=utf-8",
        (
            "evidence_binding_identity",
            "evidence_authority_identity",
            "witness_count",
        ),
        "evidence_binding_identity",
        "evidence_binding_identities",
        "evidence_binding_count",
    ),
    ArtifactSpecification(
        5,
        "evidence_binding_members.csv",
        "evidence_binding_members_csv",
        "text/csv; charset=utf-8",
        (
            "binding_member_identity",
            "evidence_binding_identity",
            "evidence_reference_identity",
            "witness_ordinal",
            "identity_contract_version",
        ),
        "binding_member_identity",
        "binding_member_identities",
        "evidence_binding_member_count",
    ),
    ArtifactSpecification(
        6,
        "summary.json",
        "summary_json",
        "application/json; charset=utf-8",
        None,
        None,
        None,
        None,
    ),
    ArtifactSpecification(
        7,
        "provenance.json",
        "provenance_json",
        "application/json; charset=utf-8",
        None,
        None,
        None,
        None,
    ),
    ArtifactSpecification(
        8,
        "publication.json",
        "publication_json",
        "application/json; charset=utf-8",
        None,
        None,
        None,
        None,
    ),
)


def canonical_json(value: object) -> bytes:
    try:
        encoded = json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        )
    except (TypeError, ValueError, UnicodeEncodeError) as error:
        raise ValueError("value is not canonical JSON") from error
    return (encoded + "\n").encode("utf-8")


def _reject_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant: {value}")


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value: dict[str, object] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def parse_canonical_json(
    content: bytes,
    *,
    required_keys: frozenset[str],
    document_name: str,
) -> dict[str, object]:
    if not isinstance(content, bytes) or not content:
        raise ValueError(f"{document_name} must be non-empty bytes")
    if content.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"{document_name} must not contain a BOM")
    try:
        text = content.decode("utf-8", errors="strict")
        value = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"malformed {document_name}") from error
    if not isinstance(value, dict) or frozenset(value) != required_keys:
        raise ValueError(f"{document_name} has unexpected schema")
    if canonical_json(value) != content:
        raise ValueError(f"{document_name} is not canonical")
    return value


def manifest_document(
    manifest: PublicationManifest,
) -> dict[str, object]:
    return {
        "publication_package_version": (
            manifest.publication_package_version
        ),
        "serialized_publication_contract_version": (
            manifest.serialized_publication_contract_version
        ),
        "publication_schema_version": (
            manifest.publication_schema_version
        ),
        "publication_identity_contract_version": (
            manifest.publication_identity_contract_version
        ),
        "manifest_identity_contract_version": (
            manifest.manifest_identity_contract_version
        ),
        "manifest_identity": manifest.manifest_identity,
        "publication_aggregate_identity": (
            manifest.publication_aggregate_identity
        ),
        "source_reconciled_registry_identity": (
            manifest.source_reconciled_registry_identity
        ),
        "artifact_count": manifest.artifact_count,
        "artifacts": [
            {
                "ordinal": value.ordinal,
                "logical_name": value.logical_name,
                "media_type": value.media_type,
                "byte_count": value.byte_count,
                "sha256": value.sha256,
            }
            for value in manifest.artifacts
        ],
    }


def publication_metadata(content: bytes) -> dict[str, object]:
    return parse_canonical_json(
        content,
        required_keys=PUBLICATION_ROOT_KEYS,
        document_name="publication.json",
    )
